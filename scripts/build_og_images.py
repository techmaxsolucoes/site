"""Generate 1200x630 Open Graph images for the site (Pillow, brand palette)."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "site" / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

FOREST = (22, 61, 50)
PAPER = (242, 233, 213)
MUTED = (157, 187, 174)
SOFT = (207, 224, 216)

FONTS = Path("C:/Windows/Fonts")
SERIF = FONTS / "georgia.ttf"
SANS = FONTS / "segoeui.ttf"
MONO = FONTS / "consola.ttf"

W, H = 1200, 630
PAD = 88


def tracked(draw, xy, text, font, fill, tracking=4):
    """Draw text with letter spacing, returning end x."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


def wrap(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""
    for w in words:
        trial = (line + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def build(name, eyebrow, headline, sub):
    img = Image.new("RGB", (W, H), FOREST)
    d = ImageDraw.Draw(img)

    f_eyebrow = ImageFont.truetype(str(MONO), 20)
    f_head = ImageFont.truetype(str(SERIF), 62)
    f_sub = ImageFont.truetype(str(SANS), 26)
    f_foot = ImageFont.truetype(str(MONO), 19)

    tracked(d, (PAD, 92), eyebrow.upper(), f_eyebrow, MUTED, tracking=3)

    lines = wrap(d, headline, f_head, W - PAD * 2 - 40)
    y = 176
    for line in lines[:3]:
        d.text((PAD, y), line, font=f_head, fill=PAPER)
        y += 78

    d.text((PAD, y + 26), sub, font=f_sub, fill=SOFT)

    # rodapé
    d.line([(PAD, H - 108), (W - PAD, H - 108)], fill=(64, 104, 90), width=1)
    tracked(d, (PAD, H - 82), "TECHMAXSOLUCOES.COM.BR", f_foot, MUTED, tracking=2)

    # marca discreta no canto
    d.text((W - PAD - 92, H - 92), "MM", font=ImageFont.truetype(str(SERIF), 44), fill=(64, 104, 90))

    path = OUT / name
    img.save(path, "JPEG", quality=88, optimize=True)
    print(name, f"{path.stat().st_size // 1024}KB")


VARIANTS = {
    "og-default.jpg": (
        "ERPNext · Localização fiscal brasileira",
        "O fiscal não é um módulo do ERP. É a operação.",
        "NF-e · SPED · CBS/IBS · Consultoria sênior",
    ),
    "og-en.jpg": (
        "ERPNext · Brazilian fiscal localization",
        "The tax layer is not a module. It is the operation.",
        "NF-e · SPED · CBS/IBS · Senior consulting",
    ),
    "og-spedir.jpg": (
        "Projeto aberto · SPEDIR",
        "A NF-e como fonte da verdade, não como saída do ERP.",
        "Arquitetura, motor tributário e telas",
    ),
    "og-nfe.jpg": (
        "Guia · Gerenciamento fiscal",
        "NF-e no ERPNext: o que quebra e como testar antes do go-live.",
        "Checklist de 12 testes, com critério de aprovação",
    ),
    "og-cases.jpg": (
        "Case studies",
        "Ten years of ERPNext in production, sector by sector.",
        "Telecom · public sector · logistics · pharma",
    ),
}


def main():
    for name, (eyebrow, headline, sub) in VARIANTS.items():
        build(name, eyebrow, headline, sub)


if __name__ == "__main__":
    main()
