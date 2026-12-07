"""Coleta posts do seu feed via o navegador já logado (controle local em :8899).

Uso: python automation/collect.py [scrolls]
Saída: automation/in/posts.json

Regras de convivência: só o seu feed, leitura, sem interação, ritmo lento.
"""
from __future__ import annotations

import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "http://127.0.0.1:8899"
HERE = Path(__file__).resolve().parent

EXTRACT_JS = r"""
(() => {
  // O feed atual usa [role=listitem] e não expõe data-urn nos posts.
  const posts = [];
  for (const it of document.querySelectorAll('[role="listitem"]')) {
    const text = (it.innerText || '').trim();
    if (text.length < 220) continue;                    // pula composer, filtros, avisos
    const lines = text.split('\n').map((s) => s.trim()).filter(Boolean);
    const nameLine = lines.find((l) => !/^feed post$/i.test(l) && !/^(follow|seguir|•)/i.test(l)) || lines[0] || '?';
    const head = nameLine.split('•')[0].trim().slice(0, 90) || '?';
    const link = it.querySelector('a[href*="urn:li:activity"], a[href*="/feed/update/"]');
    const url = link ? link.href.split('?')[0] : '';
    posts.push({
      id: url || text.slice(0, 60),
      author: head,
      text: text.slice(0, 1500),
      url,
    });
  }
  return posts;
})()
"""


def call(cmd: dict) -> dict:
    body = json.dumps(cmd).encode()
    req = urllib.request.Request(
        BASE + "/cmd", data=body, headers={"content-type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode())


def main() -> None:
    scrolls = int(__import__("sys").argv[1]) if len(__import__("sys").argv) > 1 else 6

    call({"cmd": "goto", "url": "https://www.linkedin.com/feed/", "settle": 3500})
    collected: dict[str, dict] = {}

    for i in range(scrolls):
        res = call({"cmd": "eval", "expr": EXTRACT_JS})
        for p in res.get("result") or []:
            collected.setdefault(p["id"], p)
        call({"cmd": "scroll", "y": 1200 + i * 900, "settle": 2200})
        time.sleep(1.5)

    out = HERE / "in" / "posts.json"
    out.parent.mkdir(exist_ok=True)
    payload = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "source": "linkedin-feed",
        "posts": list(collected.values()),
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(collected)} posts -> {out}")


if __name__ == "__main__":
    main()
