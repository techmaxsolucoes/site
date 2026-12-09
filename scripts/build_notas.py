"""Build the /notas/ library from content/notas/*.md.

Each note has YAML-ish front matter (key: value) and a Markdown body.
Output: site/notas/index.html, site/notas/<slug>/index.html, sitemap refresh.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(__file__)
SITE = os.path.join(HERE, "..", "site")
CONTENT = os.path.join(HERE, "..", "content", "notas")

sys.path.insert(0, HERE)
from md2html import convert  # noqa: E402

BASE_URL = "https://www.tmx.tec.br"
TRACKS = {
    "fiscal": ("Fiscal brasileiro", "Notas sobre NF-e, impostos, SPED e a reforma tributária dentro do ERPNext."),
    "tecnico": ("ERPNext na prática", "Notas de framework: scripts, datas, child tables e o que quebra em produção."),
}

HEAD = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css?v=20261210c">
<meta name="umami-website-id" content="__UMAMI_ID__">
<meta name="umami-src" content="__UMAMI_SRC__">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://techmaxsolucoes.com.br/assets/img/og-default.jpg?v=1">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{schema}
</head>
<body>
<a class="skip" href="#conteudo">Ir para o conteúdo</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">
      <span class="mark" aria-hidden="true">MM</span>
      <span class="word">Maxwell Morais<small>Techmax · ERPNext Brasil</small></span>
    </a>
    <nav class="nav" style="display:flex" aria-label="Principal">
      <a href="/#escopo">Escopo</a>
      <a href="/notas/">Notas</a>
      <a href="/#operacao">Operação</a>
      <a href="/#contato">Contato</a>
    </nav>
  </div>
</header>
"""

FOOT = """<footer class="site-footer">
  <div class="wrap footer-inner">
    <span>© 2026 Maxwell Morais · Techmax Soluções</span>
    <nav class="footer-links" aria-label="Rodapé">
      <a href="/">Início</a>
      <a href="/notas/">Notas</a>
      <a href="/#contato">Contato</a>
      <a href="https://wa.me/5511947248832" target="_blank" rel="noopener">WhatsApp</a>
    </nav>
  </div>
</footer>
<script src="/assets/track.js?v=20261210c" defer></script>
</body>
</html>
"""


def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"missing front matter: {path}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["body_md"] = m.group(2)
    return meta


def article_schema(title, desc, canonical, date):
    return (
        '<script type="application/ld+json">\n'
        '{"@context":"https://schema.org","@type":"Article",'
        f'"headline":{json.dumps(title, ensure_ascii=False)},'
        f'"description":{json.dumps(desc, ensure_ascii=False)},'
        f'"datePublished":"{date}","dateModified":"{date}",'
        f'"author":{{"@type":"Person","name":"Maxwell Morais","url":"{BASE_URL}/"}},'
        f'"publisher":{{"@type":"Organization","name":"Techmax Soluções"}},'
        f'"mainEntityOfPage":"{canonical}","inLanguage":"pt-BR"}}\n</script>'
    )


def note_page(n):
    canonical = f"{BASE_URL}/notas/{n['slug']}/"
    body = convert(n["body_md"])
    head = HEAD.format(
        title=html.escape(n["title"]) + " — Maxwell Morais",
        desc=html.escape(n["summary"]),
        canonical=canonical,
        schema=article_schema(n["title"], n["summary"], canonical, n["date"]),
    )
    crumbs = (
        '<nav class="post-meta" aria-label="Trilha">'
        f'<a href="/notas/">{TRACKS[n["track"]][0]}</a>'
        f'<span>{n["date"]}</span>'
        "</nav>"
    )
    page = f"""{head}<main id="conteudo">
  <article class="post">
    <div class="wrap">
      <div class="post-head">
        <a class="back" href="/notas/">← Todas as notas</a>
        <h1>{html.escape(n["title"])}</h1>
        <p class="standfirst">{html.escape(n["summary"])}</p>
        <div class="post-meta"><span>{TRACKS[n["track"]][0]}</span><span>{n["date"]}</span></div>
      </div>
      <div class="post-body">{body}</div>
      <div class="post-cta">
        <div>
          <h2>Tem um caso parecido?</h2>
          <p>Descreva em duas linhas o que está travando. Respondo em um dia útil.</p>
        </div>
        <a class="btn" href="https://wa.me/5511947248832?text=Ol%C3%A1%20Maxwell%2C%20li%20a%20nota%20sobre%20{html.escape(n['slug'])}%20e%20quero%20falar%20sobre%20o%20meu%20caso." target="_blank" rel="noopener">Falar no WhatsApp</a>
      </div>
    </div>
  </article>
</main>
{FOOT}"""
    return page


def index_page(notes):
    canonical = f"{BASE_URL}/notas/"
    head = HEAD.format(
        title="Notas técnicas — Maxwell Morais",
        desc="Notas curtas sobre ERPNext, fiscal brasileiro e o que quebra em produção. Curadoria das respostas do fórum oficial da Frappe.",
        canonical=canonical,
        schema="",
    )
    blocks = []
    for track, (label, blurb) in TRACKS.items():
        items = [n for n in notes if n["track"] == track]
        if not items:
            continue
        rows = []
        for n in sorted(items, key=lambda x: x["date"], reverse=True):
            rows.append(
                f'<a href="/notas/{n["slug"]}/"><span class="meta">{n["date"]}</span>'
                f'<h3>{html.escape(n["title"])}</h3><span class="arrow" aria-hidden="true">→</span></a>'
            )
        blocks.append(
            f'<section id="{track}" class="section--{"soft" if track == "fiscal" else "sage"}"><div class="wrap">'
            f'<div class="section-head"><div><span class="label">{label}</span><h2>{len(items)} notas</h2></div>'
            f"<p>{blurb}</p></div>"
            f'<div class="links">{"".join(rows)}</div></div></section>'
        )

    page = f"""{head}<main id="conteudo">
  <section class="hero" style="padding:80px 0 40px">
    <div class="wrap">
      <span class="eyebrow">Curadoria · fórum da Frappe</span>
      <h1 style="max-width:18ch">Notas de campo sobre ERPNext.</h1>
      <p class="lead">Treze anos de respostas no fórum oficial, reorganizados por tema: o problema, a causa e o teste que revela se está resolvido. Cada nota aponta para a discussão original.</p>
    </div>
  </section>
  {"".join(blocks)}
</main>
{FOOT}"""
    return page


def sitemap(notes):
    urls = [
        ("/", "1.0"),
        ("/en/", "0.9"),
        ("/erpnext-nf-e/", "0.8"),
        ("/reforma-tributaria-erpnext/", "0.8"),
        ("/consultor-erpnext/", "0.8"),
        ("/notas/", "0.8"),
        ("/recursos/checklist-nfe-go-live/", "0.7"),
        ("/spedir/", "0.9"),
        ("/spedir/xml-nfe/", "0.8"),
        ("/spedir/produto/", "0.7"),
        ("/spedir/entidades/", "0.7"),
        ("/spedir/produtos/", "0.7"),
        ("/spedir/nota-fiscal/", "0.7"),
        ("/spedir/motor-tributario/", "0.8"),
        ("/en/case-studies/", "0.8"),
        ("/en/case-studies/furniture-manufacturing/", "0.7"),
        ("/en/case-studies/pharmaceutical-distribution/", "0.7"),
        ("/en/case-studies/telecommunications/", "0.7"),
        ("/en/case-studies/logistics/", "0.7"),
        ("/en/case-studies/public-sector/", "0.7"),
        ("/en/case-studies/life-sciences/", "0.7"),
    ] + [(f"/notas/{n['slug']}/", "0.6") for n in notes]
    items = "".join(
        f"  <url><loc>{BASE_URL}{p}</loc><lastmod>2026-12-07</lastmod>"
        f"<changefreq>monthly</changefreq><priority>{pr}</priority></url>\n"
        for p, pr in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + "</urlset>\n"
    )


def main():
    notes = []
    for name in sorted(os.listdir(CONTENT)):
        if name.endswith(".md"):
            notes.append(parse(os.path.join(CONTENT, name)))

    seen = {n["slug"] for n in notes}
    if len(seen) != len(notes):
        raise SystemExit("duplicate slug in content/notas")

    for n in notes:
        out = os.path.join(SITE, "notas", n["slug"])
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(note_page(n))

    os.makedirs(os.path.join(SITE, "notas"), exist_ok=True)
    open(os.path.join(SITE, "notas", "index.html"), "w", encoding="utf-8").write(index_page(notes))
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(sitemap(notes))
    print(f"built {len(notes)} notes -> site/notas/")


if __name__ == "__main__":
    main()
