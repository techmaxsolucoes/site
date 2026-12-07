"""Painel local do radar: tudo em ./automation acessível, mais o construtor.

http://127.0.0.1:8787 — só localhost, stdlib apenas.
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
import traceback
import urllib.request
from contextlib import redirect_stdout
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTO = HERE.parent
ROOT = AUTO.parent
sys.path.insert(0, str(AUTO))

import collect  # noqa: E402
import generator  # noqa: E402
import radar  # noqa: E402

PORT = 8787
DATA = AUTO / "data"
OUT = AUTO / "out"
IN = AUTO / "in"
DATA.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
IN.mkdir(exist_ok=True)
STATE_FILE = DATA / "state.json"
POSTS_FILE = IN / "posts.json"
THEMES_FILE = AUTO / "themes.json"
CONFIG_FILE = AUTO / "config.json"

STATE = {"items": [], "decisions": {}, "drafts": {}, "meta": {}, "steps": {}}
SAFE = re.compile(r"^[A-Za-z0-9._-]+$")


def load_state():
    if STATE_FILE.exists():
        try:
            STATE.update(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass


def save_state():
    STATE_FILE.write_text(json.dumps(STATE, ensure_ascii=False, indent=1), encoding="utf-8")


def read_posts():
    if not POSTS_FILE.exists():
        return []
    return json.loads(POSTS_FILE.read_text(encoding="utf-8")).get("posts", [])


# --------------------------------------------------------------------- steps
def step_collect() -> str:
    scrolls = int(radar.CONFIG.get("scrolls") or 4)
    collect.call({"cmd": "goto", "url": "https://www.linkedin.com/feed/", "settle": 3500})
    found: dict[str, dict] = {}
    for i in range(max(1, scrolls)):
        res = collect.call({"cmd": "eval", "expr": collect.EXTRACT_JS})
        for p in res.get("result") or []:
            found.setdefault(p["id"], p)
        collect.call({"cmd": "scroll", "y": 1200 + i * 900, "settle": 2200})
        time.sleep(1.0)
    POSTS_FILE.write_text(
        json.dumps(
            {"collected_at": datetime.now().isoformat(timespec="seconds"), "posts": list(found.values())},
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    return f"{len(found)} posts coletados"


def step_radar() -> str:
    posts = read_posts()
    hits = radar.run(posts)
    stamp = date.today().isoformat()
    (OUT / f"radar-{stamp}.md").write_text(radar.digest(hits), encoding="utf-8")
    (OUT / f"radar-{stamp}.json").write_text(
        json.dumps([h.__dict__ for h in hits], ensure_ascii=False, indent=1), encoding="utf-8"
    )
    STATE["items"] = [
        {
            "id": h.id,
            "author": h.author,
            "theme": h.theme,
            "themeLabel": radar.THEMES[h.theme]["label"],
            "score": h.score,
            "url": h.url,
            "text": h.text,
            "matched": h.matched,
            "link": h.link,
        }
        for h in hits
    ]
    STATE["meta"] = {
        "backend": radar.BACKEND,
        "ranAt": time.strftime("%Y-%m-%d %H:%M", time.localtime()),
        "posts": len(posts),
    }
    return f"{len(hits)} itens acima do corte (de {len(posts)} posts)"


def item_as_hit(item: dict) -> dict:
    return {
        "theme": item["theme"],
        "score": item["score"],
        "text": item["text"],
        "url": item.get("url", ""),
        "link": item["link"],
        "matched": item.get("matched", []),
    }


def drafts_for(item: dict) -> list[dict]:
    terms = generator.terms_of(item_as_hit(item))
    out = []
    for name, tpl in generator.TEMPLATES.get(item["theme"], generator.TEMPLATES["fiscal"]):
        text = (
            tpl.replace("{t1}", terms[0])
            .replace("{t2}", terms[1])
            .replace("{t3}", terms[2])
            .replace("{theme}", item["themeLabel"].lower())
            .replace("{n}", "Três")
            .replace("{link}", f"Nota completa: {item['link']}")
        )
        out.append({"variant": name, "text": text, "issues": generator.validate(text)})
    return out


def step_drafts() -> str:
    alive = [i for i in STATE["items"] if STATE["decisions"].get(i["id"]) != "drop"]
    for item in alive:
        STATE["drafts"][item["id"]] = drafts_for(item)
    md = generator.build([item_as_hit(i) for i in alive])
    (OUT / f"drafts-{date.today().isoformat()}.md").write_text(md, encoding="utf-8")
    return f"{len(alive)} itens × 3 variações"


def step_notas() -> str:
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_notas  # noqa: PLC0415

    buf = io.StringIO()
    with redirect_stdout(buf):
        build_notas.main()
    return buf.getvalue().strip() or "biblioteca regerada"


STEPS = {
    "collect": ("Coleta do feed", step_collect),
    "radar": ("Radar", step_radar),
    "drafts": ("Rascunhos", step_drafts),
    "notas": ("Biblioteca de notas", step_notas),
}


def run_steps(names: list[str]) -> list[dict]:
    logs = []
    for name in names:
        if name not in STEPS:
            logs.append({"step": name, "ok": False, "error": "etapa desconhecida"})
            continue
        label, fn = STEPS[name]
        started = time.time()
        try:
            detail = fn()
            logs.append({"step": name, "label": label, "ok": True, "ms": int((time.time() - started) * 1000), "detail": detail})
            STATE["steps"][name] = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": True, "detail": detail}
        except Exception as e:
            logs.append({"step": name, "label": label, "ok": False, "ms": int((time.time() - started) * 1000), "error": str(e)})
            STATE["steps"][name] = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": False, "detail": str(e)}
            traceback.print_exc()
            save_state()
            break
        save_state()
    return logs


# -------------------------------------------------------------------- handler
class Handler(BaseHTTPRequestHandler):
    server_version = "RadarPanel/2.0"

    def log_message(self, fmt, *args):
        pass

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.send_header("cache-control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("content-length") or 0)
        return json.loads(self.rfile.read(length).decode()) if length else {}

    # GET ------------------------------------------------------------------
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path in ("/", "/index.html"):
            body = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/state":
            self.send_json(STATE)
            return

        if path == "/api/posts":
            posts = read_posts()
            meta = {}
            if POSTS_FILE.exists():
                try:
                    meta = json.loads(POSTS_FILE.read_text(encoding="utf-8"))
                except Exception:
                    pass
            self.send_json({"posts": posts, "collected_at": meta.get("collected_at"), "count": len(posts)})
            return

        if path == "/api/themes":
            self.send_json({"themes": json.loads(THEMES_FILE.read_text(encoding="utf-8")),
                            "config": json.loads(CONFIG_FILE.read_text(encoding="utf-8")) if CONFIG_FILE.exists() else {}})
            return

        if path == "/api/files":
            files = []
            for f in sorted(OUT.glob("*"), reverse=True):
                if f.is_file():
                    files.append({"name": f.name, "size": f.stat().st_size, "mtime": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")})
            self.send_json({"files": files})
            return

        if path == "/api/file":
            name = (query.split("name=", 1)[-1] if "name=" in query else "")
            name = urllib.request.unquote(name)
            if not SAFE.match(name) or not (OUT / name).exists():
                self.send_json({"error": "arquivo inválido"}, 404)
                return
            self.send_json({"name": name, "content": (OUT / name).read_text(encoding="utf-8", errors="replace")[:200000]})
            return

        self.send_json({"error": "not found"}, 404)

    # POST -----------------------------------------------------------------
    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            body = self.read_json()
        except Exception:
            self.send_json({"error": "invalid json"}, 400)
            return

        if path == "/api/run":
            names = body.get("steps") or list(STEPS)
            logs = run_steps(names)
            self.send_json({"ok": all(l["ok"] for l in logs), "logs": logs, "state": STATE})
            return

        if path == "/api/generate":
            item = next((i for i in STATE["items"] if i["id"] == body.get("id")), None)
            if not item:
                self.send_json({"error": "item não encontrado"}, 404)
                return
            drafts = drafts_for(item)
            STATE["drafts"][item["id"]] = drafts
            save_state()
            self.send_json({"ok": True, "drafts": drafts})
            return

        if path == "/api/decide":
            STATE["decisions"][body.get("id")] = body.get("decision")
            save_state()
            self.send_json({"ok": True})
            return

        if path == "/api/draft":
            drafts = STATE["drafts"].get(body.get("id"), [])
            for d in drafts:
                if d["variant"] == body.get("variant"):
                    d["text"] = body.get("text", d["text"])
                    d["issues"] = generator.validate(d["text"])
            STATE["drafts"][body.get("id")] = drafts
            save_state()
            self.send_json({"ok": True, "drafts": drafts})
            return

        if path == "/api/themes":
            try:
                themes = body.get("themes") or {}
                for name, t in themes.items():
                    if not {"label", "keywords", "link"} <= set(t) or not isinstance(t["keywords"], list):
                        raise ValueError(f"tema inválido: {name}")
                THEMES_FILE.write_text(json.dumps(themes, ensure_ascii=False, indent=2), encoding="utf-8")
                cfg = body.get("config")
                if isinstance(cfg, dict):
                    CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
                    radar.CONFIG.update(cfg)
                self.send_json({"ok": True})
            except Exception as e:
                self.send_json({"error": str(e)}, 400)
            return

        if path == "/api/config":
            CONFIG_FILE.write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")
            radar.CONFIG.update(body)
            self.send_json({"ok": True, "config": radar.CONFIG})
            return

        self.send_json({"error": "not found"}, 404)


def main():
    load_state()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Radar Panel -> http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
