#!/usr/bin/env python3
"""Refresh only the approved public-data section of the profile."""
import argparse
import datetime as dt
import json
import os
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
    # Scope the ephemeral workflow token to the two approved GitHub URLs.
    token = os.environ.get("GITHUB_TOKEN")
    if url in REPOS.values() and token:
        request.add_unredirected_header("Authorization", "Bearer " + token)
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

LIGHT_COLORS = {"#101c2c":"#f8fafc","#182a40":"#e8eef5","#354a61":"#c3cfdd","#f0f5fb":"#172b44","#79d5e5":"#176677","#9db8d3":"#435d76","#c3d4e6":"#34485e"}

def light_svg(svg):
    return re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: LIGHT_COLORS.get(m[0].lower(), m[0]), svg)

def render_svg(version, downloads, repos):
    # render() already validates the fields and rejects non-public repositories.
    from xml.sax.saxutils import escape
    items = [
        ("NPM LATEST", version),
        ("DOWNLOADS / LAST MONTH", f"{downloads['downloads']:,}"),
        ("KAIRO LAST PUSH", date(repos["Kairo Runtime"]["pushed_at"])),
        ("PORTFOLIO LAST PUSH", date(repos["Engineering portfolio"]["pushed_at"])),
    ]
    tiles = []
    for i, (label, value) in enumerate(items):
        x = 24 + i * 288
        tiles.append(
            f'<rect x="{x}" y="70" width="276" height="100" rx="10" fill="#182a40" stroke="#354a61"/>'
            f'<text x="{x+16}" y="96" fill="#9db8d3" font-size="13" font-weight="bold">{escape(label)}</text>'
            f'<text x="{x+16}" y="142" fill="#f0f5fb" font-size="30" font-weight="bold">{escape(value)}</text>'
        )
    window = date(downloads["start"]) + " to " + date(downloads["end"])
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220" role="img" aria-labelledby="title">'
        '<title id="title">Public engineering signals</title><rect width="1200" height="220" rx="16" fill="#101c2c"/>'
        '<g font-family="Arial, sans-serif"><text x="24" y="43" fill="#79d5e5" font-size="23" font-weight="bold">Public engineering signals</text>'
        + "".join(tiles) +
        f'<text x="24" y="199" fill="#c3d4e6" font-size="15">npm reporting window: {escape(window)} · downloads include automated installs</text>'
        '</g></svg>\n'
    )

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
    import xml.etree.ElementTree as ET
    test_repos = {"Kairo Runtime": repos["Kairo Runtime"], "Engineering portfolio": repos["Kairo Runtime"]}
    svg = render_svg("1.2.3", {"downloads": 0, "start": "2026-01-01", "end": "2026-01-31"}, test_repos)
    assert ET.fromstring(svg).tag.endswith("svg") and "1.2.3" in svg
    assert ET.fromstring(light_svg(svg)).tag.endswith("svg") and "#f8fafc" in light_svg(svg)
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
    svg = render_svg(version, downloads, repos)
    signals = {
        "schema_version": 1,
        "npm": {"package": "@kal-elsam/kairo-runtime", "latest": version,
                "downloads": downloads["downloads"], "start": date(downloads["start"]), "end": date(downloads["end"])},
        "repositories": {name: {"last_push": date(info["pushed_at"])} for name, info in repos.items()},
    }
    for relative, value in {
        "assets/metrics/public-signals.svg": svg,
        "assets/metrics/public-signals-light.svg": light_svg(svg),
        "data/public-signals.json": json.dumps(signals, indent=2, ensure_ascii=False) + "\n",
    }.items():
        asset = ROOT / relative
        asset.parent.mkdir(parents=True, exist_ok=True)
        if not asset.exists() or asset.read_text(encoding="utf-8") != value:
            asset.write_text(value, encoding="utf-8")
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
