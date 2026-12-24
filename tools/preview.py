"""Makes preview.html, a rough local copy of how GitHub will show README.md."""
import re
from pathlib import Path
root = Path(__file__).parent.parent
def inline(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\[([^\]]+)\]\(((?:[^()]|\([^)]*\))+)\)", r'<a href="\2">\1</a>', t)
html = []
text = re.sub(r"<!--.*?-->", "", (root / "README.md").read_text(encoding="utf-8"), flags=re.S)
for part in re.split(r"\n\s*\n", text):
    part = part.strip()
    head = re.match(r"(#+) (.*)", part)
    if head: html.append(f"<h{len(head[1])}>{inline(head[2])}</h{len(head[1])}>")
    elif part == "---": html.append("<hr>")
    elif re.match(r"</?(details|br)", part): html.append(part)
    elif part: html.append(f"<p>{inline(part)}</p>")
css = """body{max-width:846px;margin:24px auto;padding:0 16px;font:16px/1.5 -apple-system,"Segoe UI",sans-serif;color:#1f2328;background:#fff}
img{max-width:100%}h1,h2{border-bottom:1px solid #d1d9e0b3;padding-bottom:.3em}h1{font-size:2em}h2{font-size:1.5em}h3{font-size:1.25em}h1,h2,h3{margin:24px 0 16px;line-height:1.25}
a{color:#0969da}hr{border:0;height:4px;background:#d1d9e0}summary{cursor:pointer}details{margin-bottom:16px}
@media(prefers-color-scheme:dark){body{color:#f0f6fc;background:#0d1117}a{color:#4493f8}h1,h2{border-color:#3d444db3}hr{background:#3d444d}}"""
(root / "preview.html").write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Profile preview</title><style>{css}</style>' + "\n".join(html), encoding="utf-8")
