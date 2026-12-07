"""Radar: encontra no feed o que vale virar conteúdo.

Entrada: lista de posts (JSON) — coletados do seu feed, contatos e grupos.
Saída:   digest ranqueado (Markdown + JSON) com tema, score e o link do site
         que aquele assunto alimenta.

Usa NLTK quando instalado (stopwords PT/EN e stemmer RSLP); sem NLTK cai num
tokenizador próprio equivalente o suficiente para triagem.
"""
from __future__ import annotations

import json
import math
import re
import sys
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))


def load_config() -> dict:
    path = HERE / "config.json"
    base = {"top": 12, "min_score": 0.25, "min_terms": 2, "scrolls": 4}
    if path.exists():
        try:
            base.update(json.loads(path.read_text(encoding="utf-8")))
        except Exception:
            pass
    return base


CONFIG = load_config()

# ---------------------------------------------------------------- NLP backend
try:  # pragma: no cover - depende do ambiente
    from nltk.corpus import stopwords as _nltk_stop
    from nltk.stem import RSLPStemmer

    _RSLP = RSLPStemmer()
    STOP = set(_nltk_stop.words("portuguese")) | set(_nltk_stop.words("english"))
    BACKEND = "nltk"
except Exception:  # fallback sem dependências
    _RSLP = None
    BACKEND = "builtin"
    STOP = set(
        """a o e de da do das dos em no na nos nas por para com sem que se um uma uns umas
        ao aos as os ou mas como mais menos muito pouco sobre entre até após antes quando onde
        qual quais quem cujo sua seu suas seus meu minha nosso nossa isso isto aquilo esse essa
        este esta aquele aquela foi ser está estão era eram tem têm ter havia já não sim também
        the a an and or of to in on for with without that this these those is are was were be been
        it its as at by from we you they he she i not no yes more most very can could should would
        will just about into over after before when where which who whom whose""".split()
    )

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\-\.]*", re.I)
MULTI_RE = re.compile(r"\b[\w\-]+\b", re.I)


def stem(word: str) -> str:
    if _RSLP is not None:
        try:
            return _RSLP.stem(word)
        except Exception:
            pass
    for suf in ("mente", "ções", "ções", "ndo", "ado", "ada", "es", "s"):
        if len(word) > 4 and word.endswith(suf):
            return word[: -len(suf)]
    return word


def tokens(text: str) -> list[str]:
    raw = TOKEN_RE.findall(text.lower())
    return [stem(t) for t in raw if t not in STOP and len(t) > 2]


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


# ------------------------------------------------------------------- scoring
def keyword_score(text: str, keywords: list[str], idf: dict[str, float]) -> float:
    norm = normalize(text)
    total = 0.0
    for kw in keywords:
        if re.search(r"(?<![a-z])" + re.escape(kw.lower()) + r"(?![a-z])", norm):
            total += idf.get(kw.lower(), 1.0)
    return total


def build_idf(corpus: list[list[str]]) -> dict[str, float]:
    df: dict[str, int] = {}
    for doc in corpus:
        for term in set(doc):
            df[term] = df.get(term, 0) + 1
    n = max(len(corpus), 1)
    return {term: math.log((n + 1) / (count + 0.5)) for term, count in df.items()}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


@dataclass
class Hit:
    id: str
    author: str
    theme: str
    score: float
    url: str
    text: str
    matched: list[str]
    link: str


def load_posts(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("posts", [])
    return data


def run(posts: list[dict], top: int | None = None) -> list[Hit]:
    top = top or int(CONFIG.get("top") or 12)
    min_score = float(CONFIG.get("min_score") or 0.25)
    min_terms = int(CONFIG.get("min_terms") or 2)
    corpus = [tokens(p.get("text", "")) for p in posts]
    idf = build_idf(corpus)

    hits: list[Hit] = []
    for post, toks in zip(posts, corpus):
        if len(toks) < 8:
            continue
        text = post.get("text", "")
        best_theme, best_score, best_matched = None, 0.0, []
        for name, theme in THEMES.items():
            score = keyword_score(text, theme["keywords"], idf)
            if score > best_score:
                norm = normalize(text)
                matched = [k for k in theme["keywords"] if re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", norm)]
                best_theme, best_score, best_matched = name, score, matched
        # exige pelo menos dois termos do tema: um só quase sempre é falso positivo
        if not best_theme or len(best_matched) < min_terms:
            continue
        # normaliza por tamanho para não premiar só posts longos
        score = best_score / math.sqrt(len(toks))
        if score < min_score:
            continue
        hits.append(
            Hit(
                id=post.get("id") or post.get("url", "")[-40:],
                author=post.get("author", "?"),
                theme=best_theme,
                score=round(score, 3),
                url=post.get("url", ""),
                text=text.strip(),
                matched=best_matched,
                link=THEMES[best_theme]["link"],
            )
        )

    hits.sort(key=lambda h: h.score, reverse=True)

    # dedupe por similaridade de vocabulário
    kept: list[Hit] = []
    seen: list[set[str]] = []
    for h in hits:
        toks = set(tokens(h.text))
        if any(jaccard(toks, s) > 0.55 for s in seen):
            continue
        seen.append(toks)
        kept.append(h)
        if len(kept) >= top:
            break
    return kept


def digest(hits: list[Hit]) -> str:
    today = date.today().isoformat()
    lines = [
        f"# Radar — {today}",
        "",
        f"{len(hits)} itens acima do corte. Backend de NLP: **{BACKEND}**.",
        "",
    ]
    for i, h in enumerate(hits, 1):
        theme_label = THEMES[h.theme]["label"]
        lines += [
            f"## {i}. [{theme_label}] score {h.score}",
            f"**{h.author}** · {h.url}",
            "",
            "> " + h.text[:420].replace("\n", " "),
            "",
            f"Termos: {', '.join(h.matched[:6])}",
            f"Destino no site: {h.link}",
            "",
        ]
    return "\n".join(lines)


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "in" / "posts.json"
    out_dir = HERE / "out"
    out_dir.mkdir(exist_ok=True)

    posts = load_posts(src)
    hits = run(posts)
    stamp = date.today().isoformat()

    (out_dir / f"radar-{stamp}.md").write_text(digest(hits), encoding="utf-8")
    (out_dir / f"radar-{stamp}.json").write_text(
        json.dumps([asdict(h) for h in hits], ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"{len(hits)} hits -> {out_dir / f'radar-{stamp}.md'} ({BACKEND})")


if __name__ == "__main__":
    main()
