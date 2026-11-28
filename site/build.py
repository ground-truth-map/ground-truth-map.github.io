#!/usr/bin/env python3
"""Build the GitHub Pages site from the Entries under cities/. Stdlib only.

    python3 site/build.py            # writes _site/index.html
"""
import html
import json
import pathlib
import re
import shutil
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/ground-truth-map/ground-truth-map.github.io"
FIELD = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$")
PHOTO = re.compile(r"photos/[a-z0-9-]+/[a-z0-9-]+\.jpg$")
LINK = re.compile(r"\[([^\]]+)\]\((https://[^\s)]+)\)")
# English text -> [Traditional, Simplified]. Anything missing shows in English.
WORDS = json.loads((ROOT / "site" / "i18n.json").read_text(encoding="utf-8"))


def parse(path):
    """Return (title, {field: [values]}) for one Entry."""
    title, fields, current = path.stem.replace("-", " ").title(), {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("#"):
            title = line.lstrip("# ")
            current = None
        elif match := FIELD.match(line):
            current = fields.setdefault(match[1], [])
            if match[2]:
                current.append(match[2])
        elif line.startswith("- ") and current is not None:
            current.append(line[2:])
    for key, values in fields.items():
        fields[key] = [v for v in values if not v.startswith("[unverified")]
    return title, fields


def inline(text):
    """Escape contributor text, keeping only https Markdown links."""
    out, end = [], 0
    for match in LINK.finditer(text):
        out.append(html.escape(text[end:match.start()]))
        out.append(f'<a href="{html.escape(match[2])}" rel="noopener nofollow">{html.escape(match[1])}</a>')
        end = match.end()
    out.append(html.escape(text[end:]))
    return "".join(out)


def tr(text, key=None, *args):
    """Escaped text in every language we have for it."""
    other = WORDS.get(key or text)
    if not other:
        return inline(text)
    return "".join(f'<span data-l="{code}" lang="{tag}">{inline(value.format(*args) if args else value)}</span>'
                   for code, tag, value in zip(("en", "hant", "hans"), ("en", "zh-Hant", "zh-Hans"), [text, *other]))


def pretty(slug):
    special = {"unsorted": "Not yet placed", "multiple": "Multiple locations"}
    return special.get(slug) or slug.replace("-", " ").title()


def point(f):
    """(lat, lng) from the Coordinates field, or None."""
    match = re.match(r"(-?\d{1,2}(?:\.\d+)?),\s*(-?\d{1,3}(?:\.\d+)?)$", (f.get("Coordinates") or [""])[0])
    return (float(match[1]), float(match[2])) if match else None


def kml(places):
    marks = "".join(f"<Placemark><name>{html.escape(n)}</name><Point><coordinates>{lng},{lat}</coordinates></Point></Placemark>"
                    for n, (lat, lng) in places)
    return ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2">'
            f"<Document><name>ground-truth</name>{marks}</Document></kml>")


def photos(f):
    """The Entry's photo paths that really are files under photos/."""
    return [p for p in f.get("Photo", []) if PHOTO.match(p) and (ROOT / p).is_file() and not (ROOT / p).is_symlink()]


def card(number, city, hood, path):
    title, f = parse(path)
    at = point(f)
    first = lambda *keys: next((f[k][0] for k in keys if f.get(k)), "")
    chinese = first("Chinese name", "Chinese area")
    address = first("Address", "Area")
    if address.startswith("[unverified"):
        address = ""
    verified = first("Verified")
    visited = bool(verified) and verified != "not yet"
    maps = first("Google Maps")
    if not re.match(r"https://(maps\.google\.com|maps\.app\.goo\.gl|www\.google\.com/maps)[/?]", maps):
        maps = ""

    parts = [f'<article class="card" data-city="{html.escape(city)}" data-hood="{html.escape(hood)}" id="p{number}"'
             + (f' data-lat="{at[0]}" data-lng="{at[1]}"' if at else "") + ">"]
    parts.append(f'<p class="num">{number:02d}</p>')
    parts.append(f'<p class="where">{tr(pretty(hood))}</p>')
    if chinese:
        parts.append(f'<p class="zh" lang="{"zh-Hans" if city == "shenzhen" else "zh-Hant"}">{html.escape(chinese)}</p>')
    parts.append(f"<h3>{tr(title)}</h3>")
    for photo in photos(f):
        parts.append(f'<a class="photo" href="{photo}" target="_blank"><img src="{photo}" alt="{html.escape(title)}" loading="lazy"></a>')
    stocks = f.get("What they stock / what they do", [])
    if stocks:
        parts.append("<ul>" + "".join(f"<li>{tr(s)}</li>" for s in stocks) + "</ul>")

    facts = [("Address", [address] if address else []),
             ("Chinese address", f.get("Chinese address", [])),
             ("Nearest MTR", f.get("Nearest MTR", [])),
             ("Phone", f.get("Phone", [])),
             ("Hours", f.get("Hours", [])),
             ("Notes", f.get("Notes", [])),
             ("Source", f.get("Source", []))]
    rows = "".join(f"<dt>{tr(k)}</dt>" + "".join(f"<dd>{tr(v)}</dd>" for v in vs) for k, vs in facts if vs)
    if rows:
        parts.append(f"<details><summary>{tr('Details')}</summary><dl>{rows}</dl></details>")

    status = tr(f"Verified {verified}", "Verified {}", verified) if visited else tr("Recommended, not yet visited")
    parts.append(f'<footer><span class="status{" seen" if visited else ""}">{status}</span><span class="actions">')
    if at:
        parts.append('<button type="button" data-show>' + tr("Show pin") + '</button>')
    if address:
        parts.append(f'<button type="button" data-copy="{html.escape(address)}">{tr("Copy address")}</button>')
    if maps:
        parts.append(f'<a class="map" href="{html.escape(maps)}" rel="noopener">{tr("Map")} ↗</a>')
    source_url = f"{REPO}/blob/main/{quote(path.relative_to(ROOT).as_posix())}"
    parts.append(f'<a href="{source_url}">{tr("Edit")}</a></span></footer></article>')
    return "".join(parts), (title, at) if at else None


def build():
    cities, cards, hoods, places = [], [], {}, []
    for city_dir in sorted(p for p in (ROOT / "cities").iterdir() if p.is_dir()):
        city = city_dir.name
        cities.append(city)
        for path in sorted(city_dir.glob("shops/*/*.md"), key=lambda p: (p.parent.name == "unsorted", p)):
            if path.name == "README.md" or path.is_symlink():
                continue
            hood = path.parent.name
            hoods.setdefault(hood, set()).add(city)
            markup, place = card(len(cards) + 1, city, hood, path)
            cards.append(markup)
            if place:
                places.append(place)

    chip = lambda kind, value, label, extra="": (
        f'<button type="button" data-{kind}="{html.escape(value)}" aria-pressed="false"{extra}>{tr(label)}</button>')
    city_chips = "".join(chip("pick-city", c, pretty(c)) for c in cities)
    hood_chips = "".join(chip("pick-hood", h, pretty(h), f' data-in="{" ".join(sorted(hoods[h]))}"')
                         for h in sorted(hoods, key=lambda h: (h == "unsorted", h)))

    page = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{t:([^}]+)\}\}", lambda m: tr(m[1]), page)
    for key, value in {"CITIES": city_chips, "HOODS": hood_chips, "CARDS": "\n".join(cards),
                       "COUNT": str(len(cards)), "REPO": REPO}.items():
        page = page.replace("{{" + key + "}}", value)
    out = ROOT / "_site"
    out.mkdir(exist_ok=True)
    shutil.rmtree(out / "photos", ignore_errors=True)
    if (ROOT / "photos").is_dir():
        shutil.copytree(ROOT / "photos", out / "photos", ignore=shutil.ignore_patterns(".*"))
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "places.kml").write_text(kml(places), encoding="utf-8")
    print(f"{len(places)} pins, {len(cards)} entries -> _site/index.html")


if __name__ == "__main__":
    build()
