#!/usr/bin/env python3
"""Embed the canonical benchmark JSON in the static viewer."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r'(<script type="application/json" id="benchmarkData">\n).*?(\n</script>)', re.S)


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if index.html is out of date")
    args = parser.parse_args()
    models = [read_json(entry["file"]) for entry in read_json("data/manifest.json")["models"]]
    questions = read_json("data/questions.json")["questions"]
    payload = json.dumps({"questions": questions, "models": models}, ensure_ascii=False, separators=(",", ":"))
    # Even a literal closing script tag in a model answer must remain JSON text.
    payload = payload.replace("<", r"\u003c")
    page = ROOT / "index.html"
    original = page.read_text(encoding="utf-8")
    updated, count = BLOCK.subn(lambda match: match[1] + payload + match[2], original)
    if count != 1:
        parser.exit(1, "Expected exactly one benchmarkData script in index.html.\n")
    if args.check:
        if updated != original:
            parser.exit(1, "Run python3 scripts/bundle_data.py to refresh index.html.\n")
    elif updated != original:
        page.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
