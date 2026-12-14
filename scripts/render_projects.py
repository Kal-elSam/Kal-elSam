#!/usr/bin/env python3
"""Generate the selected-project gallery from explicitly curated public metadata."""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
PUBLIC_REPOSITORIES = {
    "https://github.com/Kal-elSam/harness",
    "https://github.com/Kal-elSam/Portafolio",
}
PUBLIC_PACKAGE = "https://www.npmjs.com/package/@kal-elsam/kairo-runtime"

def load_projects():
    data = json.loads((ROOT / "data/projects.json").read_text(encoding="utf-8"))
    if data["schema_version"] != 1 or set(data) != {"schema_version", "projects"}:
        raise ValueError("Unsupported project catalog")
    projects = data["projects"]
    if not isinstance(projects, list) or not projects:
        raise ValueError("Project catalog is empty")
    ids = set()
    for p in projects:
        expected = {"id", "title", "category", "summary", "alt", "visibility", "technologies", "showcase", "image", "repository", "package", "evidence"}
        if set(p) != expected:
            raise ValueError("Unexpected project fields")
        ident = p["id"]
        if not isinstance(ident, str) or not ident.isascii() or not ident.isalnum() or ident in ids:
            raise ValueError("Invalid or duplicate project ID")
        ids.add(ident)
        if p["showcase"] != f"showcases/{ident}.md" or p["image"] != f"assets/projects/{ident}.svg":
            raise ValueError("Invalid project asset paths")
        for field in ("title", "category", "summary", "alt"):
            if not isinstance(p[field], str) or not p[field].strip() or "\n" in p[field] or "|" in p[field]:
                raise ValueError("Invalid project text")
        if not isinstance(p["technologies"], list) or not p["technologies"] or not all(isinstance(v, str) and v.strip() for v in p["technologies"]):
            raise ValueError("Invalid technology list")
        visibility = p["visibility"]
        if visibility == "private-source":
            if p["repository"] is not None or p["package"] is not None or p["evidence"] != "curated-description":
                raise ValueError("Private project must not publish repository or package URLs")
        elif visibility == "open-source":
            if p["repository"] not in PUBLIC_REPOSITORIES or p["package"] not in (None, PUBLIC_PACKAGE) or p["evidence"] != "public-source":
                raise ValueError("Unapproved public project source")
        elif visibility == "public-portfolio":
            if p["repository"] not in PUBLIC_REPOSITORIES or p["package"] is not None or p["evidence"] != "public-case-studies":
                raise ValueError("Unapproved public portfolio source")
        else:
            raise ValueError("Unknown project visibility")
        for path in (p["showcase"], p["image"], p["image"].replace(".svg", "-light.svg")):
            if not (ROOT / path).is_file():
                raise ValueError(f"Missing project asset: {path}")
    return projects

def render(projects):
    cards = []
    for p in projects:
        dark = p["image"]
        light = dark.replace(".svg", "-light.svg")
        alt = html.escape(p["alt"], quote=True)
        cards.append(
            f'<a href="{p["showcase"]}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="{dark}">'
            f'<source media="(prefers-color-scheme: light)" srcset="{light}">'
            f'<img src="{dark}" alt="{alt}" width="100%"></picture></a>'
        )
    if len(cards) % 2:
        cards.append("")
    rows = [START, "| | |", "| :---: | :---: |"]
    rows.extend(f"| {cards[i]} | {cards[i+1]} |" for i in range(0, len(cards), 2))
    rows.append(END)
    return "\n".join(rows)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    file = ROOT / "README.md"
    original = file.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Missing or duplicate gallery markers")
    before, tail = original.split(START)
    _, after = tail.split(END)
    updated = before + render(load_projects()) + after
    if args.check:
        if original != updated:
            raise ValueError("Project gallery is stale; run scripts/render_projects.py")
        print("Validated curated project catalog and generated gallery.")
    elif original != updated:
        file.write_text(updated, encoding="utf-8")

if __name__ == "__main__":
    main()
