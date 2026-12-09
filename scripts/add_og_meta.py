"""Add Open Graph / Twitter card image metadata to every page (idempotent)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BASE = "https://techmaxsolucoes.com.br"
VER = "?v=1"

ALT = {
    "og-default.jpg": "Maxwell Morais — consultor ERPNext, localização fiscal brasileira",
    "og-en.jpg": "Maxwell Morais — ERPNext consultant, Brazilian fiscal localization",
    "og-spedir.jpg": "SPEDIR — a NF-e como fonte da verdade no ERPNext",
    "og-nfe.jpg": "Guia de NF-e no ERPNext — o que quebra e como testar",
    "og-cases.jpg": "Case studies — ERPNext em produção, por setor",
}


def variant_for(rel: str) -> str:
    if rel.startswith("en/case-studies"):
        return "og-cases.jpg"
    if rel.startswith("spedir"):
        return "og-spedir.jpg"
    if rel == "en/index.html":
        return "og-en.jpg"
    if rel == "erpnext-nf-e/index.html":
        return "og-nfe.jpg"
    return "og-default.jpg"


def block(img: str) -> str:
    return (
        f'<meta property="og:image" content="{BASE}/assets/img/{img}{VER}">\n'
        f'<meta property="og:image:width" content="1200">\n'
        f'<meta property="og:image:height" content="630">\n'
        f'<meta property="og:image:alt" content="{ALT[img]}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
    )


def main():
    changed = 0
    for path in sorted(SITE.rglob("*.html")):
        rel = path.relative_to(SITE).as_posix()
        text = path.read_text(encoding="utf-8")
        if "og:image" in text:
            continue
        img = variant_for(rel)
        if "</head>" not in text:
            print("skip (sem </head>):", rel)
            continue
        text = text.replace("</head>", block(img) + "</head>", 1)
        path.write_text(text, encoding="utf-8")
        changed += 1
    print(f"{changed} página(s) atualizada(s)")


if __name__ == "__main__":
    main()
