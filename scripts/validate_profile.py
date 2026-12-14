#!/usr/bin/env python3
"""Validate the public profile without network access or dependencies."""
import datetime as dt
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

def local_target(document, target):
    url = urlsplit(target)
    if url.scheme or url.netloc or not url.path:
        return None
    path = (document.parent / unquote(url.path)).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Link leaves the public profile: {target}")
    return path

def validate_links():
    targets = 0
    for document in ROOT.rglob("*.md"):
        if ".git" in document.parts:
            continue
        source = document.read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)\s]+)\)", source)
        links += re.findall(r'\b(?:href|src|srcset)="([^"]+)"', source)
        for target in links:
            path = local_target(document, target)
            if path is not None:
                if not path.exists():
                    raise ValueError(f"Broken local reference in {document.relative_to(ROOT)}: {target}")
                targets += 1
    return targets

def validate_svg():
    files = list((ROOT / "assets").rglob("*.svg"))
    for path in files:
        root = ET.parse(path).getroot()
        if root.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"Invalid SVG root: {path.name}")
        for element in root.iter():
            tag = element.tag.rsplit("}", 1)[-1]
            if tag in ("script", "foreignObject"):
                raise ValueError(f"Unsafe SVG element: {path.name}: {tag}")
            for name, value in element.attrib.items():
                local_name = name.rsplit("}", 1)[-1]
                if local_name.lower().startswith("on") or (
                    local_name == "href" and not value.startswith("#")
                ):
                    raise ValueError(f"Unexpected SVG reference: {path.name}")
        if not path.stem.endswith("-light") and not path.with_name(path.stem + "-light.svg").exists():
            raise ValueError(f"Missing light theme for {path.name}")
    return len(files)

def validate_data():
    calendar = json.loads((ROOT / "data/contributions.json").read_text(encoding="utf-8"))
    if calendar["schema_version"] != 1 or calendar["source"] != "https://github.com/users/Kal-elSam/contributions":
        raise ValueError("Invalid calendar contract")
    days = calendar["days"]
    if not 350 <= len(days) <= 371:
        raise ValueError("Unexpected calendar length")
    dates = [dt.date.fromisoformat(d["date"]) for d in days]
    if any(b - a != dt.timedelta(days=1) for a, b in zip(dates, dates[1:])):
        raise ValueError("Calendar dates are not contiguous")
    read_on = dt.date.fromisoformat(calendar["read_on"])
    if dates[-1] > read_on:
        raise ValueError("Invalid snapshot date")
    for day in days:
        if type(day["level"]) is not int or not 0 <= day["level"] <= 4:
            raise ValueError("Invalid activity level")
        if day["count"] is not None and (type(day["count"]) is not int or day["count"] < 0):
            raise ValueError("Invalid contribution count")
    signals = json.loads((ROOT / "data/public-signals.json").read_text(encoding="utf-8"))
    if signals["schema_version"] != 1 or signals["npm"]["package"] != "@kal-elsam/kairo-runtime":
        raise ValueError("Invalid public signals contract")
    if set(signals["repositories"]) != {"Kairo Runtime", "Engineering portfolio"}:
        raise ValueError("Unexpected repository in public signals")
    npm = signals["npm"]
    if type(npm["downloads"]) is not int or npm["downloads"] < 0:
        raise ValueError("Invalid npm download count")
    if dt.date.fromisoformat(npm["start"]) > dt.date.fromisoformat(npm["end"]):
        raise ValueError("Invalid download window")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for marker in ("<!-- PUBLIC-SIGNALS:START -->", "<!-- PUBLIC-SIGNALS:END -->"):
        if readme.count(marker) != 1:
            raise ValueError("Managed section marker missing or duplicated")

def main():
    links = validate_links()
    svg = validate_svg()
    validate_data()
    subprocess.run([sys.executable, str(ROOT / "scripts/render_projects.py"), "--check"], check=True)
    print(f"Validated {links} local references, {svg} SVG files and 3 versioned public data contracts.")

if __name__ == "__main__":
    main()
