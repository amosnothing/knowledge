"""Decorate the Quartz output without changing the Markdown or the search index."""
from html import escape
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

root = Path(sys.argv[1])
css = Path(__file__).with_name("notebook.css").read_text()
(root / "static/hills.svg").write_bytes(Path(__file__).with_name("hills.svg").read_bytes())
notes = json.loads((root / "static/contentIndex.json").read_text())
rows = []
for slug, note in notes.items():
    if slug == "index" or not note.get("filePath"):
        continue
    path = Path("content") / note["filePath"]
    if not path.is_file():
        continue
    date = subprocess.check_output(
        ["git", "log", "-1", "--format=%cI", "--", str(path)], text=True
    ).strip() or note.get("date", "")
    link = f'<a class="internal" href="./{quote(slug)}">{escape(note["title"])}</a>'
    rows.append((date, link))
recent = '<section class="updates"><h3>最近更新</h3>'
for date, link in sorted(rows, reverse=True)[:5]:
    recent += f'<div>{link}<time>{escape(date[:10])}</time></div>'
recent += '</section>'

for file in root.rglob("*.html"):
    doc = file.read_text()
    if 'id="quartz-root"' not in doc:
        continue
    doc = doc.replace("</head>", f'<style id="notebook">{css}</style></head>', 1)
    if file == root / "index.html":
        doc = doc.replace("</a> · ", "</a>")
        hero = '<div class="el-p">'
        doc = doc.replace(hero, hero + f'<h1>{escape(notes["index"]["title"])}</h1>', 1)
        marker = '<div class="toc"'
        if marker not in doc:
            marker = '<div class="backlinks"'
        doc = doc.replace(marker, recent + marker, 1)
    file.write_text(doc)
