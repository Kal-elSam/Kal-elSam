#!/usr/bin/env python3
"""Refresh only the approved public-data section of the profile."""
import argparse
import datetime as dt
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- PUBLIC-SIGNALS:START -->"
END = "<!-- PUBLIC-SIGNALS:END -->"
REPOS = {
    "Kairo Runtime": "https://api.github.com/repos/Kal-elSam/harness",
    "Engineering portfolio": "https://api.github.com/repos/Kal-elSam/Portafolio",
}
NPM = "https://registry.npmjs.org/@kal-elsam%2Fkairo-runtime/latest"
DOWNLOADS = "https://api.npmjs.org/downloads/point/last-month/@kal-elsam/kairo-runtime"

def get(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": "Kal-elSam-public-profile",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)

def date(value):
    return dt.date.fromisoformat(value[:10]).isoformat()

def render(version, downloads, repos):
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.+-]+)?", version):
        raise ValueError("Unexpected npm version")
    count = downloads["downloads"]
    if type(count) is not int or count < 0:
        raise ValueError("Invalid download count")
    start, end = date(downloads["start"]), date(downloads["end"])
    if start > end:
        raise ValueError("Invalid reporting window")
    lines = [
        "| Public signal | Latest available evidence |",
        "| --- | --- |",
        f"| Kairo Runtime — npm stable tag | `{version}` |",
        f"| npm downloads | {count:,} ({start} to {end}) |",
    ]
    for label, info in repos.items():
        if info.get("private") is not False:
            raise ValueError("Refusing non-public repository metadata")
        lines.append(f"| {label} — last repository push | {date(info['pushed_at'])} |")
    return "\n".join(lines) + "\n\nSource: public GitHub and npm APIs. Download counts include automated installs and are not unique users."

def replace_section(source, block):
    if source.count(START) != 1 or source.count(END) != 1:
        raise ValueError("Expected exactly one managed section")
    before, rest = source.split(START)
    _, after = rest.split(END)
    return before + START + "\n" + block + "\n" + END + after

def self_test():
    repos = {"Kairo Runtime": {"private": False, "pushed_at": "2026-01-02T12:00:00Z"}}
    block = render("1.2.3", {"downloads": 0, "start": "2026-01-01", "end": "2026-01-31"}, repos)
    sample = "before\n" + START + "\nold\n" + END + "\nafter"
    updated = replace_section(sample, block)
    assert "1.2.3" in updated and "0 (2026-01-01" in updated
    assert updated.startswith("before\n") and updated.endswith("\nafter")
    assert replace_section(updated, block) == updated
    try:
        render("1.2.3", {"downloads": 1, "start": "2026-01-01", "end": "2026-01-31"}, {"Kairo": {"private": True}})
    except ValueError:
        pass
    else:
        raise AssertionError("Private metadata was accepted")
    print("Profile generator self-test passed.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    # No private repository credentials or private URLs are used.
    version = get(NPM)["version"]
    downloads = get(DOWNLOADS)
    repos = {name: get(url) for name, url in REPOS.items()}
    block = render(version, downloads, repos)
    readme = ROOT / "README.md"
    source = readme.read_text(encoding="utf-8")
    updated = replace_section(source, block)
    if updated != source:
        readme.write_text(updated, encoding="utf-8")
        print("Public signals changed.")
    else:
        print("No changes.")

if __name__ == "__main__":
    main()
