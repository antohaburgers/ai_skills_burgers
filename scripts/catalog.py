#!/usr/bin/env python3
"""Build/check the read-only resource index. No network or third-party packages."""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
AXES = ("performance", "quality", "ease", "versatility", "mobile")
LABELS = ("скорость", "качество", "простота", "универсальность", "мобильность")
FIELDS = ("name", "purpose", "technology", "license", "commercial", "reference",
          "size", "dependencies", "mobile", "pages", "effort", "example", "limitations")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load():
    data = json.loads((ROOT / "catalog/entries.json").read_text(encoding="utf-8"))
    seen = set()
    urls = set()
    for entry in data["entries"]:
        ident = entry["id"]
        require(ident not in seen and entry["url"] not in urls, "Duplicate entry: " + ident)
        seen.add(ident)
        urls.add(entry["url"])
        require(entry["category"] in data["categories"], "Unknown category: " + ident)
        require(urlparse(entry["url"]).scheme == "https", "Invalid URL: " + ident)
        require(all(isinstance(entry[k], str) and entry[k].strip() for k in FIELDS), "Empty fields: " + ident)
        require(set(entry["ratings"]) == set(AXES), "Invalid rating axes: " + ident)
        require(all(v is None or (type(v) is int and 1 <= v <= 5) for v in entry["ratings"].values()), "Invalid rating: " + ident)
        require(entry["rating_basis"] in {"preliminary", "measured"}, "Rating basis: " + ident)
        if entry["rating_basis"] == "measured":
            require(bool(entry.get("measurement")), "Missing measurement: " + ident)
        require(entry["status"] in {"source-reviewed", "discovery-index", "tested", "used", "obsolete"}, "Invalid status: " + ident)
        require(bool(entry["skills"]) and all((ROOT / "skills" / s / "SKILL.md").is_file() for s in entry["skills"]), "Unknown skill: " + ident)
    return data

def render(data, category):
    lines = ["# " + data["categories"][category], "", "Оценки 1–5: " + " / ".join(LABELS) + ". Прочерк — нет оценки. Recommended — с чего начать, не гарантия FPS.", ""]
    entries = [e for e in data["entries"] if e["category"] == category]
    for e in sorted(entries, key=lambda x: (not x["recommended"], x["name"].lower())):
        score = " / ".join("—" if e["ratings"][k] is None else str(e["ratings"][k]) for k in AXES)
        label = " · Recommended" if e["recommended"] else ""
        basis = "предварительно" if e["rating_basis"] == "preliminary" else "замерено"
        lines += [f'## [{e["name"]}]({e["url"]}){label}', "", e["purpose"],
                  f'- **Лицензия:** {e["license"]}. {e["commercial"]}',
                  f'- **Версия и размер:** {e["reference"]}. {e["size"]}',
                  f'- **Интеграция:** {e["technology"]}. {e["dependencies"]} {e["effort"]}',
                  f'- **Мобильность/Pages:** {e["mobile"]} {e["pages"]}',
                  f'- **Пример:** {e["example"]}', f'- **Ограничения:** {e["limitations"]}',
                  f'- **Проверка:** {e["status"]}; оценки {score} ({basis}).', ""]
        if e["package"]:
            lines[-1:-1] = [f'- [Точная версия в npm]({e["package"]})']
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--render", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--category")
    parser.add_argument("--skill")
    parser.add_argument("--recommended", action="store_true")
    args = parser.parse_args()
    data = load()
    if args.render or args.check:
        for category in data["categories"]:
            file = ROOT / "catalog" / category / "README.md"
            body = render(data, category)
            if args.render:
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(body, encoding="utf-8")
            else:
                require(file.is_file() and file.read_text(encoding="utf-8") == body, f"Stale index: {category}")
        print(f'{len(data["entries"])} entries, {len(data["categories"])} categories.')
        return
    require(not args.category or args.category in data["categories"], "Unknown category")
    require(not args.skill or (ROOT / "skills" / args.skill / "SKILL.md").is_file(), "Unknown skill")
    for e in data["entries"]:
        if args.category and e["category"] != args.category or args.skill and args.skill not in e["skills"] or args.recommended and not e["recommended"]:
            continue
        print(f'{e["name"]} [{e["license"]}; {e["status"]}] — {e["url"]}')

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
