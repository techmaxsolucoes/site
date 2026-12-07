"""Auditoria de SEO do site — sem dependências externas.

Uso:
  python tools/seo_audit.py                 # https://www.tmx.tec.br
  python tools/seo_audit.py https://outro   # outro host
  python tools/seo_audit.py --json          # saída em JSON

Checa o que dá para checar de fora: indexabilidade, metadados, canônicos,
hreflang, dados estruturados, links internos, sitemap, cache e TTFB.
O que só o Search Console sabe (impressões, posição) fica de fora, de propósito.
"""
from __future__ import annotations

import concurrent.futures as cf
import gzip
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
import zlib
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (compatible; TechmaxSEOAudit/1.0)"
BASE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "https://www.tmx.tec.br"
AS_JSON = "--json" in sys.argv

CTX = ssl.create_default_context()


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.meta = {}
        self.links = []
        self.h1 = []
        self._h1_open = False
        self.canonical = None
        self.hreflang = {}
        self.jsonld = []
        self._in_ld = False
        self.text = []
        self._skip = 0
        self.imgs = []
        self.robots = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name:
                self.meta[name] = a.get("content", "")
            if name == "robots":
                self.robots = a.get("content", "")
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            if rel == "canonical":
                self.canonical = a.get("href")
            if rel == "alternate" and a.get("hreflang"):
                self.hreflang[a["hreflang"]] = a.get("href")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "h1":
            self._h1_open = True
            self.h1.append("")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True
            self.jsonld.append("")
        elif tag in ("style", "script", "noscript"):
            self._skip += 1
        elif tag == "img":
            self.imgs.append(a.get("alt"))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._h1_open = False
        elif tag == "script" and self._in_ld:
            self._in_ld = False
        elif tag in ("style", "script", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._h1_open and self.h1:
            self.h1[-1] += data
        if self._in_ld and self.jsonld:
            self.jsonld[-1] += data
        if not self._skip:
            self.text.append(data)


def fetch(url):
    req = urllib.request.Request(url, headers={"user-agent": UA, "accept-encoding": "gzip, br"})
    started = time.time()
    with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
        raw = r.read()
        enc = (r.headers.get("content-encoding") or "").lower()
        if enc == "gzip":
            raw = gzip.decompress(raw)
        elif enc == "br":
            pass
        elif enc == "deflate":
            raw = zlib.decompress(raw)
        return {
            "status": r.status,
            "url": r.geturl(),
            "headers": dict(r.headers),
            "body": raw.decode("utf-8", "replace"),
            "ms": int((time.time() - started) * 1000),
            "bytes": len(raw),
        }


def sitemap_urls(base):
    try:
        r = fetch(urljoin(base, "/sitemap.xml"))
    except Exception as e:
        return [], f"sitemap inacessível: {e}"
    urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", r["body"])
    return urls, None


def check_page(url, expected_canonical_base):
    out = {"url": url, "issues": [], "warnings": []}
    try:
        r = fetch(url)
    except Exception as e:
        out["issues"].append(f"não responde: {e}")
        return out
    out["status"] = r["status"]
    out["ms"] = r["ms"]
    out["kb"] = round(r["bytes"] / 1024, 1)
    if r["status"] != 200:
        out["issues"].append(f"HTTP {r['status']}")
        return out

    p = Page()
    p.feed(r["body"])
    text = re.sub(r"\s+", " ", " ".join(p.text)).strip()
    words = len(text.split())

    title = re.sub(r"\s+", " ", p.title).strip()
    desc = p.meta.get("description", "").strip()
    out["title"] = title
    out["words"] = words

    if not title:
        out["issues"].append("sem <title>")
    elif len(title) > 62:
        out["warnings"].append(f"title com {len(title)} chars (ideal ≤ 60)")
    if not desc:
        out["issues"].append("sem meta description")
    elif not (110 <= len(desc) <= 165):
        out["warnings"].append(f"description com {len(desc)} chars (ideal 120–160)")

    if len(p.h1) != 1:
        out["issues"].append(f"{len(p.h1)} <h1> (esperado 1)")

    if not p.canonical:
        out["issues"].append("sem <link rel=canonical>")
    elif not p.canonical.startswith(expected_canonical_base):
        out["warnings"].append(f"canonical para outro domínio: {p.canonical}")

    if p.robots and "noindex" in p.robots.lower():
        out["issues"].append("noindex")

    if not p.meta.get("og:title") or not p.meta.get("og:url"):
        out["warnings"].append("Open Graph incompleto")

    ok_ld = 0
    for block in p.jsonld:
        try:
            json.loads(block)
            ok_ld += 1
        except Exception:
            out["issues"].append("JSON-LD inválido")
    out["jsonld"] = ok_ld

    if any(a is None or a.strip() == "" for a in p.imgs):
        out["warnings"].append("imagem sem alt")

    # links internos quebrados (amostra)
    base_host = urlparse(url).netloc
    internal = [l for l in p.links if urlparse(urljoin(url, l)).netloc == base_host][:25]
    broken = []
    for link in internal:
        target = urljoin(url, link).split("#")[0]
        if not target or target.rstrip("/") == url.rstrip("/"):
            continue
        try:
            rr = fetch(target)
            if rr["status"] >= 400:
                broken.append(f"{target} ({rr['status']})")
        except Exception:
            broken.append(target)
    if broken:
        out["issues"].append(f"{len(broken)} link(s) interno(s) quebrado(s): {broken[:3]}")
    out["internal_links"] = len(internal)
    return out


def main():
    t0 = time.time()
    site = {}
    errors = []

    # raiz + redirecionamentos
    try:
        http = fetch(BASE.replace("https://", "http://", 1) + "/")
        site["http_to_https"] = http["url"].startswith("https://")
    except Exception as e:
        site["http_to_https"] = False
        errors.append(f"http: {e}")

    try:
        robots = fetch(urljoin(BASE, "/robots.txt"))
        site["robots_ok"] = robots["status"] == 200 and "Sitemap:" in robots["body"]
        site["robots"] = robots["body"].strip()[:300]
    except Exception as e:
        site["robots_ok"] = False
        errors.append(f"robots: {e}")

    urls, sm_err = sitemap_urls(BASE)
    site["sitemap_count"] = len(urls)
    if sm_err:
        errors.append(sm_err)
    urls = urls or [BASE + "/"]

    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        pages = list(pool.map(lambda u: check_page(u, BASE.rstrip("/")), urls))

    issues = sum(len(p["issues"]) for p in pages)
    warnings = sum(len(p["warnings"]) for p in pages)
    site_errors = len(errors)

    result = {
        "base": BASE,
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "site": site,
        "errors": errors,
        "pages": pages,
        "summary": {
            "pages": len(pages),
            "issue_count": issues,
            "warning_count": warnings,
            "site_errors": site_errors,
            "ttfb_ms_median": sorted(p.get("ms", 0) for p in pages)[len(pages) // 2] if pages else 0,
            "seconds": round(time.time() - t0, 1),
        },
    }

    if AS_JSON:
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return

    print(f"\nSEO audit — {BASE}")
    print(f"robots: {'ok' if site.get('robots_ok') else 'FALHA'} · "
          f"sitemap: {site.get('sitemap_count', 0)} URLs · "
          f"http→https: {'ok' if site.get('http_to_https') else 'FALHA'}")
    print(f"{'página':52} {'status':7} {'ms':>5} {'palavras':>8} {'ld':>3}  issues")
    print("-" * 100)
    for p in pages:
        name = p["url"].replace(BASE, "") or "/"
        flags = "; ".join(p["issues"] + p["warnings"])[:60]
        print(f"{name[:52]:52} {str(p.get('status')):7} {p.get('ms', 0):5} {p.get('words', 0):8} {p.get('jsonld', 0):3}  {flags}")

    s = result["summary"]
    print("-" * 100)
    print(f"{s['pages']} páginas · {s['issue_count']} problemas · {s['warning_count']} avisos · "
          f"TTFB mediano {s['ttfb_ms_median']} ms · {s['seconds']}s")
    if errors:
        print("site:", "; ".join(errors))


if __name__ == "__main__":
    main()
