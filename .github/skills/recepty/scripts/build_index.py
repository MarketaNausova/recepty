#!/usr/bin/env python3
"""Regenerates the recipe index in README.md. Usage: build_index.py [repo_root]"""
import re
import sys
from collections import defaultdict
from pathlib import Path

START, END = "<!-- INDEX:START -->", "<!-- INDEX:END -->"
RECIPES = "kategorie"  # folder holding one subfolder per category
CZ = "aábcčdďeéěfghiíjklmnňoópqrřsštťuúůvwxyýzž"


def sort_key(text):
    text = text.lower()
    key, i = [], 0
    while i < len(text):
        if text[i:i + 2] == "ch":  # in the Czech alphabet "ch" follows "h"
            key.append(CZ.index("h") * 2 + 1)
            i += 2
            continue
        c = text[i]
        key.append(CZ.index(c) * 2 if c in CZ else ord(c) - 1000)
        i += 1
    return key


def parse(path):
    m = re.match(r"---\r?\n(.*?)\r?\n---", path.read_text(encoding="utf-8"), re.S)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip("\"'")
    if "nazev" not in meta or "kategorie" not in meta:
        return None
    tags = meta.get("stitky", "").strip("[]")
    meta["stitky"] = [t.strip().strip("\"'") for t in tags.split(",") if t.strip()]
    return meta


def anchor(text):
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


def build(root):
    by_cat, by_tag = defaultdict(list), defaultdict(list)
    for path in root.glob(f"{RECIPES}/*/*.md"):
        if path.parent.name.startswith("."):
            continue
        meta = parse(path)
        if not meta:
            continue
        entry = (meta["nazev"], path.relative_to(root).as_posix(), meta["stitky"])
        by_cat[meta["kategorie"]].append(entry)
        for tag in meta["stitky"]:
            by_tag[tag].append(entry)

    lines = [START, "", "## Kategorie", ""]
    for cat in sorted(by_cat, key=sort_key):
        lines.append(f"- [{cat}](#{anchor(cat)}) ({len(by_cat[cat])})")
    for cat in sorted(by_cat, key=sort_key):
        lines += ["", f"## {cat}", ""]
        for name, rel, tags in sorted(by_cat[cat], key=lambda e: sort_key(e[0])):
            suffix = " — " + " ".join(f"`{t}`" for t in tags) if tags else ""
            lines.append(f"- [{name}]({rel}){suffix}")
    if by_tag:
        lines += ["", "## Štítky", ""]
        for tag in sorted(by_tag, key=sort_key):
            links = ", ".join(
                f"[{n}]({r})" for n, r, _ in sorted(by_tag[tag], key=lambda e: sort_key(e[0]))
            )
            lines.append(f"- **{tag}**: {links}")
    lines += ["", END]
    return "\n".join(lines)


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").expanduser().resolve()
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# recepty\n"
    block = build(root)
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if pattern.search(text):
        text = pattern.sub(lambda _: block, text)
    else:
        text = text.rstrip("\n") + "\n\n" + block
    readme.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
    print(f"Index updated: {readme}")


if __name__ == "__main__":
    main()
