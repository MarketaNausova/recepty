#!/usr/bin/env python3
"""Generates the HTML version of the recipes into docs/. Usage: build_html.py [repo_root]"""
import html
import re
import shutil
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from build_index import RECIPES, parse, sort_key

ASSETS = Path(__file__).resolve().parent.parent / "assets"
OUT = "docs"

PAGE = """<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
{body}
</body>
</html>
"""


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def link(m):
    label, url = m.group(1), m.group(2)
    # only http(s) and relative links; blocks javascript: and similar schemes
    if not re.match(r"https?://|[^:]*$", url):
        return label
    if "://" in url:
        return f'<a href="{url}" rel="noopener">{label}</a>'
    html_url = re.sub(r"[.]md(#|$)", r".html\1", url)
    return f'<a href="{html_url}">{label}</a>'


def inline(text):
    text = html.escape(text.strip())
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*(\S[^*]*?)\*(?![*\w])", r"<em>\1</em>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)


def checkbox(text):
    return f'<label><input type="checkbox"><span>{inline(text)}</span></label>'


def blocks(lines, steps=False):
    out, para, lst = [], [], None

    def flush():
        nonlocal para, lst
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para = []
        if lst and lst["items"]:
            tag = "ol" if lst["kind"] == "ol" else "ul"
            attr = ' class="checklist"' if lst["kind"] == "check" else ""
            if lst["kind"] == "ol":
                attr = ' class="kroky"' if steps else ""
                if lst["start"] != 1:
                    attr += f' start="{lst["start"]}"'
            items = "\n".join(f"<li>{i}</li>" for i in lst["items"])
            out.append(f"<{tag}{attr}>\n{items}\n</{tag}>")
        lst = None

    def add(kind, item, start=1):
        nonlocal lst
        if para or (lst and lst["kind"] != kind):
            flush()
        if not lst:
            lst = {"kind": kind, "items": [], "start": start}
        if item:
            lst["items"].append(item)

    for line in lines:
        if m := re.match(r"(#{1,6})\s+(.*)", line):
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif m := re.match(r"\s*[-*] \[[ xX]\]\s*(.*)", line):
            add("check", checkbox(m.group(1)))
        elif m := re.match(r"\s*[-*](?:\s+(.*)|$)", line):
            add("ul", inline(m.group(1) or ""))
        elif m := re.match(r"\s*(\d+)\.\s+(.*)", line):
            add("ol", checkbox(m.group(2)) if steps else inline(m.group(2)), int(m.group(1)))
        elif not line.strip():
            flush()
        elif lst and lst["items"] and line[:1].isspace():
            lst["items"][-1] += " " + inline(line)
        else:
            if lst:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def tag_list(tags, root):
    items = "".join(f'<li><a href="{root}index.html#stitek-{slug(t)}">{html.escape(t)}</a></li>' for t in tags)
    return f'<ul class="stitky">{items}</ul>' if tags else ""


def render_recipe(path, meta):
    body = re.sub(r"^---\r?\n.*?\r?\n---\r?\n", "", path.read_text(encoding="utf-8"), count=1, flags=re.S)
    parts = re.split(r"^## ", body, flags=re.M)
    sections = []
    for part in parts[1:]:
        title, _, rest = part.partition("\n")
        cls = slug(title)
        content = blocks(rest.splitlines(), steps=cls == "postup")
        if not content:
            continue
        if 'type="checkbox"' in content:
            content += '\n<button type="button" class="reset">Odškrtat vše</button>'
        sections.append(f'<section class="{cls}">\n<h2>{inline(title)}</h2>\n{content}\n</section>')
    page = f"""<nav class="top"><a href="../index.html">← Všechny recepty</a></nav>
<main class="recept">
<header>
{blocks(parts[0].splitlines())}
{tag_list(meta["stitky"], "../")}
<label class="prepinac" hidden><input type="checkbox" id="nezhasinat" autocomplete="off"> Nezhasínat obrazovku</label>
</header>
<div class="obsah">
{chr(10).join(sections)}
</div>
</main>
<script src="../recept.js"></script>"""
    return PAGE.format(title=html.escape(meta["nazev"]), root="../", body=page)


def render_index(by_cat, by_tag):
    nav = "".join(
        f'<li><a href="#{slug(c)}">{html.escape(c)}</a> <small>({len(by_cat[c])})</small></li>'
        for c in sorted(by_cat, key=sort_key)
    )
    cats = []
    for cat in sorted(by_cat, key=sort_key):
        items = "\n".join(
            f'<li><a class="nazev" href="{rel}">{html.escape(name)}</a>{tag_list(tags, "")}</li>'
            for name, rel, tags in sorted(by_cat[cat], key=lambda e: sort_key(e[0]))
        )
        cats.append(f'<section id="{slug(cat)}">\n<h2>{html.escape(cat)}</h2>\n<ul class="recepty">\n{items}\n</ul>\n</section>')
    tags = "\n".join(
        f'<dt id="stitek-{slug(t)}">{html.escape(t)}</dt><dd>'
        + ", ".join(f'<a href="{r}">{html.escape(n)}</a>' for n, r, _ in sorted(by_tag[t], key=lambda e: sort_key(e[0])))
        + "</dd>"
        for t in sorted(by_tag, key=sort_key)
    )
    body = f"""<main class="index">
<h1>Recepty</h1>
<nav><ul class="kategorie">{nav}</ul></nav>
{chr(10).join(cats)}
<section id="stitky">
<h2>Štítky</h2>
<dl class="stitky-seznam">
{tags}
</dl>
</section>
</main>"""
    return PAGE.format(title="Recepty", root="", body=body)


def build(root):
    out = root / OUT
    out.mkdir(exist_ok=True)
    by_cat, by_tag, written = defaultdict(list), defaultdict(list), set()
    for path in (root / RECIPES).glob("*/*.md"):
        if path.parent.name.startswith("."):
            continue
        meta = parse(path)
        if not meta:
            continue
        rel = path.relative_to(root / RECIPES).with_suffix(".html").as_posix()
        target = out / rel
        target.parent.mkdir(exist_ok=True)
        target.write_text(render_recipe(path, meta), encoding="utf-8")
        written.add(target)
        entry = (meta["nazev"], rel, meta["stitky"])
        by_cat[meta["kategorie"]].append(entry)
        for tag in meta["stitky"]:
            by_tag[tag].append(entry)

    # remove pages of recipes that were deleted or moved to another category
    for old in out.glob("*/*.html"):
        if old not in written:
            old.unlink()
    for folder in out.iterdir():
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()

    (out / "index.html").write_text(render_index(by_cat, by_tag), encoding="utf-8")
    for asset in ASSETS.iterdir():
        shutil.copy(asset, out / asset.name)
    (out / ".nojekyll").touch()
    return len(written)


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").expanduser().resolve()
    count = build(root)
    print(f"HTML generated: {count} recipes in {root / OUT}")


if __name__ == "__main__":
    main()
