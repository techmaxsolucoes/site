"""Minimal, dependency-free Markdown -> styled HTML for Word import.

Covers only the constructs used in the strategy documents: h1-h3, paragraphs,
tables, ordered/unordered lists (incl. task lists), blockquotes, code fences,
horizontal rules, bold/italic/inline code/links.
"""
import html
import re
import sys

CSS = """
body { font-family: 'Segoe UI', 'Calibri', sans-serif; font-size: 10.5pt; color: #1F2937; line-height: 1.45; }
h1 { font-family: 'Segoe UI Semibold', 'Segoe UI', sans-serif; font-size: 24pt; color: #0F172A; margin: 0 0 6pt 0; page-break-after: avoid; }
h2 { font-family: 'Segoe UI Semibold', 'Segoe UI', sans-serif; font-size: 15pt; color: #0B5E8A; margin: 20pt 0 8pt 0; border-bottom: 1.5pt solid #D6E4EF; padding-bottom: 3pt; page-break-after: avoid; }
h3 { font-family: 'Segoe UI Semibold', 'Segoe UI', sans-serif; font-size: 12pt; color: #1E3A5F; margin: 14pt 0 6pt 0; page-break-after: avoid; }
p { margin: 0 0 7pt 0; }
ul, ol { margin: 0 0 8pt 0; padding-left: 18pt; }
li { margin: 0 0 3pt 0; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0 12pt 0; font-size: 9pt; }
th { background-color: #EAF2F8; color: #0F172A; border: 0.75pt solid #C9D8E4; padding: 5pt 6pt; text-align: left; font-weight: bold; }
td { border: 0.75pt solid #D8E2EA; padding: 5pt 6pt; vertical-align: top; }
blockquote { margin: 10pt 0; padding: 9pt 12pt; background-color: #F4F9FC; border-left: 3pt solid #0B5E8A; }
blockquote p { margin: 0; }
code { font-family: 'Cascadia Mono', Consolas, monospace; font-size: 9.5pt; background-color: #F1F5F9; padding: 0 2pt; }
hr { border: none; border-top: 0.75pt solid #D8E2EA; margin: 12pt 0; }
a { color: #0B5E8A; }
.lede { color: #475569; font-size: 10pt; }
"""


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    return text


def convert(md: str) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)

    def is_table_row(s):
        return s.strip().startswith("|") and s.strip().endswith("|")

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append("<pre style=\"font-family:Consolas,monospace;font-size:9pt;background:#F1F5F9;padding:8pt;border:0.75pt solid #D8E2EA;\">" + "\n".join(buf) + "</pre>")
            continue

        m = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue

        if stripped in ("---", "***", "___"):
            out.append("<hr/>")
            i += 1
            continue

        if is_table_row(stripped):
            rows = []
            while i < n and is_table_row(lines[i].strip()):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            html_rows = []
            for idx, row in enumerate(body):
                tag = "th" if idx == 0 else "td"
                html_rows.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in row) + "</tr>")
            out.append("<table>" + "".join(html_rows) + "</table>")
            continue

        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote><p>" + "<br/>".join(inline(b) for b in buf if b) + "</p></blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped) or re.match(r"^\d+\.\s+", stripped):
            ordered = bool(re.match(r"^\d+\.\s+", stripped))
            items = []
            while i < n:
                cur = lines[i].strip()
                mm = re.match(r"^\d+\.\s+(.*)$", cur) if ordered else re.match(r"^[-*]\s+(.*)$", cur)
                if not mm:
                    break
                txt = mm.group(1)
                if txt.startswith("[ ] "):
                    txt = "&#9744; " + txt[4:]
                elif txt.startswith("[x] "):
                    txt = "&#9745; " + txt[4:]
                items.append(inline(txt))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>")
            continue

        buf = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,3}\s|[-*]\s|\d+\.\s|>|\||```)", lines[i].strip()) and lines[i].strip() not in ("---", "***", "___"):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")

    return "\n".join(out)


def main(src, dst, title):
    md = open(src, encoding="utf-8").read()
    body = convert(md)
    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{CSS}</style></head><body>{body}</body></html>"""
    open(dst, "w", encoding="utf-8").write(doc)
    print(dst, len(doc))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "Document")
