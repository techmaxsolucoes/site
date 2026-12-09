"""Generate the flagship case-study diagrams as SVG (no runtime dependencies)."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "assets" / "img" / "cases"
OUT.mkdir(parents=True, exist_ok=True)

FOREST = "#163D32"
DEEP = "#0F2A23"
PAPER = "#F2E9D5"
SAGE = "#DDE8DC"
INK = "#272B28"
MUTED = "#5E675F"
LINE = "#C4CFC2"

SANS = "Inter, Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'JetBrains Mono', Consolas, monospace"


def head(w, h, bg="#FFFFFF"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
    )


def label(x, y, text, size=10, color=MUTED, family=MONO, spacing="0.16em", anchor="start", weight="600"):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" '
        f'letter-spacing="{spacing}" text-anchor="{anchor}" font-weight="{weight}" '
        f'style="text-transform:uppercase">{text}</text>'
    )


def text(x, y, s, size=15, color=INK, family=SANS, anchor="start", weight="400"):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>'
    )


def box(x, y, w, h, fill="#fff", stroke=LINE, rx=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'


def arrow(x1, y1, x2, y2, color=MUTED, dashed=False, width=1.2):
    dash = ' stroke-dasharray="4 4"' if dashed else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{dash} '
        f'marker-end="url(#arw)"/>'
    )


MARKER = (
    '<defs><marker id="arw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
    f'<path d="M0 0 L10 5 L0 10 z" fill="{MUTED}"/></marker></defs>'
)


def telecom_topology():
    w, h = 1240, 620
    s = head(w, h) + MARKER
    cx, cy = w / 2, 300
    s += label(48, 46, "Telecom · integration topology")
    s += text(48, 84, "One core, 250 contracted services", 26, FOREST, SERIF)

    s += box(cx - 130, cy - 60, 260, 120, FOREST, FOREST)
    s += text(cx, cy - 12, "ERPNext core", 19, PAPER, SANS, "middle", "600")
    s += text(cx, cy + 14, "billing · provisioning · collections", 11, "#CFE0D8", SANS, "middle")
    s += text(cx, cy + 36, "10,000 documents / day", 11, "#8FB3A6", MONO, "middle", "600")

    nodes = [
        ("Billing", -1), ("Provisioning", 1), ("Collections", -1), ("CRM", 1),
        ("Tax engine", -1), ("Reporting", 1), ("Inventory", -1), ("Field ops", 1),
        ("Payments", -1), ("Messaging", 1), ("Docs", -1), ("Alerts", 1),
    ]
    import math
    n = len(nodes)
    for i, (name, side) in enumerate(nodes):
        ang = math.pi * (0.18 + 0.64 * (i / (n - 1)))
        x = cx - math.cos(ang) * 470
        y = cy + math.sin(ang) * 200
        bw, bh = 150, 46
        s += arrow(cx + (bw if x > cx else -130), cy + (0 if abs(x - cx) > 200 else -60), x + bw / 2, y + bh / 2, LINE, True, 1)
        s += box(x - bw / 2, y - bh / 2, bw, bh)
        s += text(x, y + 5, name, 12.5, INK, SANS, "middle", "500")

    s += label(w - 48, h - 34, "+ 238 services · each with owner, retry and alert", 10, MUTED, MONO, "0.14em", "end")
    return s + "</svg>"


def telecom_timeline():
    w, h = 1240, 300
    s = head(w, h) + MARKER
    s += label(48, 44, "Telecom · production timeline")
    y = 160
    s += f'<line x1="70" y1="{y}" x2="{w - 70}" y2="{y}" stroke="{LINE}" stroke-width="2"/>'
    marks = [
        (2014, "SAP replaced", "cutover with no planned downtime"),
        (2016, "250 services", "integration contracts formalised"),
        (2019, "10k / day", "volume in steady state"),
        (2024, "10 years", "same core, new services"),
    ]
    span = marks[-1][0] - marks[0][0]
    for year, title, sub in marks:
        x = 70 + (year - 2014) / span * (w - 140)
        s += f'<circle cx="{x}" cy="{y}" r="7" fill="{FOREST}" stroke="#fff" stroke-width="3"/>'
        s += text(x, y - 26, str(year), 13, FOREST, MONO, "middle", "700")
        s += text(x, y + 34, title, 14, INK, SANS, "middle", "600")
        s += text(x, y + 54, sub, 11.5, MUTED, SANS, "middle")
    return s + "</svg>"


def public_migration():
    w, h = 1240, 560
    s = head(w, h) + MARKER
    s += label(48, 46, "Public sector · migration path")
    s += text(48, 84, "Forty thousand users, cut over by function", 26, FOREST, SERIF)

    s += box(60, 150, 250, 110, "#F7F2E6", LINE)
    s += text(185, 190, "Microsoft Dynamics NAV", 13, INK, SANS, "middle", "600")
    s += text(185, 214, "customisations accumulated", 11.5, MUTED, SANS, "middle")
    s += text(185, 234, "knowledge in few people", 11.5, MUTED, SANS, "middle")

    stages = [("Workshops", "manufacturing"), ("Retail points", "stock + POS"), ("Services", "orders + billing")]
    x0 = 420
    for i, (name, sub) in enumerate(stages):
        x = x0 + i * 210
        s += arrow(310 if i == 0 else x - 40, 205, x, 205)
        s += box(x, 150, 190, 110, "#fff", LINE)
        s += text(x + 95, 188, name, 14, INK, SANS, "middle", "600")
        s += text(x + 95, 210, sub, 11.5, MUTED, SANS, "middle")
        s += text(x + 95, 236, f"stage {i + 1}", 10, FOREST, MONO, "middle", "600")

    s += box(x0 + 630, 150, 200, 110, FOREST, FOREST)
    s += text(x0 + 730, 192, "ERPNext", 16, PAPER, SANS, "middle", "600")
    s += text(x0 + 730, 216, "one core", 11.5, "#CFE0D8", SANS, "middle")
    s += arrow(x0 + 590, 205, x0 + 630, 205)

    s += label(60, 330, "Access model")
    roles = [
        ("Workshop floor", "task-level access, no billing visibility"),
        ("Retail point", "own stock and sales, read-only elsewhere"),
        ("Administration", "reporting over operational data, no extracts"),
    ]
    for i, (r, d) in enumerate(roles):
        y = 360 + i * 54
        s += box(60, y, 520, 44, "#FBFAF5", LINE)
        s += text(78, y + 28, r, 13, INK, SANS, "start", "600")
        s += text(230, y + 28, d, 12, MUTED, SANS)

    s += label(w - 60, 330, "40,000 active users", 11, FOREST, MONO, "0.16em", "end")
    s += text(w - 60, 356, "different roles, different screens", 12, MUTED, SANS, "end")
    return s + "</svg>"


def public_timeline():
    w, h = 1240, 300
    s = head(w, h)
    s += label(48, 44, "Public sector · timeline")
    y = 160
    s += f'<line x1="70" y1="{y}" x2="{w - 70}" y2="{y}" stroke="{LINE}" stroke-width="2"/>'
    marks = [
        (2018, "NAV assessed", "customisations mapped"),
        (2020, "Pilot cutover", "one workshop, validated"),
        (2022, "Full migration", "retail and services on ERPNext"),
        (2024, "Steady state", "reporting without extracts"),
    ]
    span = marks[-1][0] - marks[0][0]
    for year, title, sub in marks:
        x = 70 + (year - 2018) / span * (w - 140)
        s += f'<circle cx="{x}" cy="{y}" r="7" fill="{FOREST}" stroke="#fff" stroke-width="3"/>'
        s += text(x, y - 26, str(year), 13, FOREST, MONO, "middle", "700")
        s += text(x, y + 34, title, 14, INK, SANS, "middle", "600")
        s += text(x, y + 54, sub, 11.5, MUTED, SANS, "middle")
    return s + "</svg>"


def main():
    files = {
        "telecom-topology.svg": telecom_topology,
        "telecom-timeline.svg": telecom_timeline,
        "public-migration.svg": public_migration,
        "public-timeline.svg": public_timeline,
    }
    for name, fn in files.items():
        (OUT / name).write_text(fn(), encoding="utf-8")
        print("wrote", name, len(fn()))


if __name__ == "__main__":
    main()
