#!/usr/bin/env python3
"""Fetch the anonymously visible GitHub calendar. Preserve the prior snapshot on failure."""
import argparse
import datetime as dt
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/users/Kal-elSam/contributions"

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.days = {}
        self.tooltips = {}
        self.current_tooltip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            day = a["data-date"]
            level = int(a["data-level"])
            if day in self.days:
                raise ValueError("Duplicate calendar day")
            self.days[day] = (level, a.get("id"), a.get("data-count"))
        if tag == "tool-tip" and a.get("for"):
            self.current_tooltip = a["for"]
            self.tooltips[self.current_tooltip] = ""

    def handle_data(self, data):
        if self.current_tooltip is not None:
            self.tooltips[self.current_tooltip] += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.current_tooltip = None

    def result(self, now):
        days = []
        for date, (level, ident, raw) in sorted(self.days.items()):
            parsed = dt.date.fromisoformat(date)
            if not 0 <= level <= 4 or parsed > now:
                raise ValueError("Invalid calendar day")
            tip = self.tooltips.get(ident, "")
            if raw is not None and raw.isdecimal():
                count = int(raw)
            elif re.search(r"\bno contributions?\b", tip, re.I):
                count = 0
            else:
                match = re.search(r"\b([\d,]+) contributions?\b", tip, re.I)
                count = int(match[1].replace(",", "")) if match else None
            days.append({"date": date, "level": level, "count": count})
        if not 350 <= len(days) <= 371:
            raise ValueError("Expected a full-year calendar")
        dates = [dt.date.fromisoformat(d["date"]) for d in days]
        if any(b - a != dt.timedelta(days=1) for a, b in zip(dates, dates[1:])):
            raise ValueError("Calendar days are not contiguous")
        if (now - dates[-1]).days > 2:
            raise ValueError("Calendar is stale")
        return {"schema_version": 1, "source": URL, "read_on": now.isoformat(), "days": days}

def render(snapshot, dark):
    days = snapshot["days"]
    colors = ["#263749", "#0e6249", "#1b9b60", "#38bc70", "#80e69e"] if dark else ["#e4eaf0", "#a5d6af", "#58b86b", "#28864c", "#146735"]
    bg, title, ink = ("#101c2c", "#79d5e5", "#d0dce9") if dark else ("#f8fafc", "#176677", "#34485e")
    offset = (dt.date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
    step = 20 if (offset + len(days) + 6) // 7 > 54 else 21
    cells = []
    for i, day in enumerate(days):
        n = i + offset
        label = f"{day['count']} contributions" if day["count"] is not None else f"GitHub activity level {day['level']}"
        cells.append(f'<rect x="{30+n//7*step}" y="{69+n%7*21}" width="17" height="17" rx="3" fill="{colors[day["level"]]}"><title>{day["date"]}: {label}</title></rect>')
    if all(d["count"] is not None for d in days):
        label = f"{sum(d['count'] for d in days):,} contributions"
    else:
        label = f"{sum(d['level'] > 0 for d in days)} active days"
    legend = "".join(f'<rect x="{1058+i*16}" y="223" width="13" height="13" rx="2" fill="{color}"/>' for i, color in enumerate(colors))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="270" viewBox="0 0 1200 270" role="img" aria-labelledby="title">'
        f'<title id="title">GitHub contribution calendar — {days[0]["date"]} to {days[-1]["date"]}</title><rect width="1200" height="270" rx="16" fill="{bg}"/>'
        f'<g font-family="Arial, sans-serif"><text x="30" y="36" font-size="23" font-weight="bold" fill="{title}">GitHub contribution calendar</text>'
        f'<text x="1168" y="36" text-anchor="end" font-size="21" font-weight="bold" fill="{ink}">{label}</text>'
        + "".join(cells)
        + f'<text x="30" y="236" font-size="16" fill="{ink}">{days[0]["date"]} to {days[-1]["date"]} · read {snapshot["read_on"]}</text>'
        f'<text x="30" y="257" font-size="12" fill="{ink}">Visible GitHub calendar · dated snapshot</text>'
        f'<text x="1024" y="236" font-size="13" fill="{ink}">Less</text>{legend}<text x="1144" y="236" font-size="13" fill="{ink}">More</text></g></svg>'
        + "\n"
    )

def self_test():
    import xml.etree.ElementTree as ET
    today = dt.date(2026, 1, 1)
    p = CalendarParser()
    for i in range(366):
        day = today - dt.timedelta(days=365-i)
        p.feed(f'<td id="d{i}" data-date="{day}" data-level="1"></td><tool-tip for="d{i}">2 contributions on {day}</tool-tip>')
    result = p.result(today)
    assert sum(d["count"] for d in result["days"]) == 732
    assert ET.fromstring(render(result, True)).tag.endswith("svg")
    assert "#f8fafc" in render(result, False)
    try:
        CalendarParser().result(today)
    except ValueError:
        pass
    else:
        raise AssertionError("Empty data accepted")
    print("Calendar parser and renderer tests passed.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; public profile calendar)", "Accept": "text/html", "Accept-Language": "en-US,en;q=0.9"})
    # Intentionally no token or cookies: this is the anonymous public view.
    with urllib.request.urlopen(req, timeout=25) as response:
        html = response.read(2_000_000).decode("utf-8")
    parser = CalendarParser()
    parser.feed(html)
    snapshot = parser.result(dt.datetime.now(dt.timezone.utc).date())
    # Generate and validate all outputs before writing any.
    import xml.etree.ElementTree as ET
    dark, light = render(snapshot, True), render(snapshot, False)
    ET.fromstring(dark)
    ET.fromstring(light)
    data = json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n"
    for name, value in {"data/contributions.json": data, "assets/metrics/contributions.svg": dark, "assets/metrics/contributions-light.svg": light}.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text(encoding="utf-8") != value:
            path.write_text(value, encoding="utf-8")
    print("Public calendar refreshed.")

if __name__ == "__main__":
    main()
