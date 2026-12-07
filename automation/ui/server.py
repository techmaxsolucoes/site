"""UI local para o radar de conteúdo.

Sobe em http://127.0.0.1:8787 — só localhost. Sem dependências além da stdlib.
Reaproveita collect.py, radar.py e generator.py.
"""
from __future__ import annotations

import json
import mimetypes
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTO = HERE.parent
sys.path.insert(0, str(AUTO))

import collect  # noqa: E402
import generator  # noqa: E402
import radar  # noqa: E402

PORT = 8787
DATA = AUTO / "data"
DATA.mkdir(exist_ok=True)
STATE_FILE = DATA / "state.json"
POSTS_FILE = AUTO / "in" / "posts.json"

STATE = {"items": [], "decisions": {}, "drafts": {}, "meta": {}}


def load_state() -> None:
    if STATE_FILE.exists():
        try:
            STATE.update(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass


def save_state() -> None:
    STATE_FILE.write_text(json.dumps(STATE, ensure_ascii=False, indent=1), encoding="utf-8")


def collect_feed(scrolls: int = 4) -> int:
    collect.call({"cmd": "goto", "url": "https://www.linkedin.com/feed/", "settle": 3500})
    found: dict[str, dict] = {}
    for i in range(max(1, scrolls)):
        res = collect.call({"cmd": "eval", "expr": collect.EXTRACT_JS})
        for p in res.get("result") or []:
            found.setdefault(p["id"], p)
        collect.call({"cmd": "scroll", "y": 1200 + i * 900, "settle": 2200})
        time.sleep(1.2)
    POSTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    POSTS_FILE.write_text(
        json.dumps({"collected_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "posts": list(found.values())}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    return len(found)


def run_radar() -> list[dict]:
    posts = json.loads(POSTS_FILE.read_text(encoding="utf-8")).get("posts", [])
    hits = radar.run(posts)
    items = []
    for h in hits:
        items.append(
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
        )
    STATE["items"] = items
    STATE["meta"] = {
        "backend": radar.BACKEND,
        "ranAt": time.strftime("%Y-%m-%d %H:%M", time.localtime()),
        "posts": len(posts),
    }
    save_state()
    return items


def drafts_for(item: dict) -> list[dict]:
    hit = {
        "theme": item["theme"],
        "score": item["score"],
        "text": item["text"],
        "url": item.get("url", ""),
        "link": item["link"],
        "matched": item.get("matched", []),
    }
    terms = generator.terms_of(hit)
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


class Handler(BaseHTTPRequestHandler):
    server_version = "RadarUI/1.0"

    def log_message(self, fmt, *args):  # silêncio no console
        pass

    # ------------------------------------------------------------------ helpers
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
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode())

    # --------------------------------------------------------------------- GET
    def do_GET(self):
        path = self.path.split("?")[0]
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
        self.send_json({"error": "not found"}, 404)

    # -------------------------------------------------------------------- POST
    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            body = self.read_json()
        except Exception:
            self.send_json({"error": "invalid json"}, 400)
            return

        if path == "/api/collect":
            try:
                n = collect_feed(int(body.get("scrolls") or 4))
                items = run_radar()
                self.send_json({"ok": True, "collected": n, "items": items, "meta": STATE["meta"]})
            except Exception as e:
                self.send_json({"ok": False, "error": f"coleta falhou: {e}"}, 502)
            return

        if path == "/api/radar":
            try:
                self.send_json({"ok": True, "items": run_radar(), "meta": STATE["meta"]})
            except Exception as e:
                self.send_json({"ok": False, "error": str(e)}, 500)
            return

        if path == "/api/generate":
            item = next((i for i in STATE["items"] if i["id"] == body.get("id")), None)
            if not item:
                self.send_json({"ok": False, "error": "item não encontrado"}, 404)
                return
            drafts = drafts_for(item)
            STATE["drafts"][item["id"]] = drafts
            save_state()
            self.send_json({"ok": True, "drafts": drafts})
            return

        if path == "/api/decide":
            item_id = body.get("id")
            STATE["decisions"][item_id] = body.get("decision")
            save_state()
            self.send_json({"ok": True})
            return

        if path == "/api/draft":
            item_id = body.get("id")
            drafts = STATE["drafts"].get(item_id, [])
            for d in drafts:
                if d["variant"] == body.get("variant"):
                    d["text"] = body.get("text", d["text"])
                    d["issues"] = generator.validate(d["text"])
            STATE["drafts"][item_id] = drafts
            save_state()
            self.send_json({"ok": True, "drafts": drafts})
            return

        self.send_json({"error": "not found"}, 404)


def main():
    load_state()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Radar UI -> http://127.0.0.1:{PORT}")
    print("Ctrl+C para parar.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
