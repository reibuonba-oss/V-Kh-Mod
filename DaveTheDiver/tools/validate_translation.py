#!/usr/bin/env python3
"""Validate the extracted Dave the Diver localization CSV.

Usage:
  python tools/validate_translation.py translation/DaveTheDiver_Vietnamese_Final.csv
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

REQUIRED_COLUMNS = {
    "String ID",
    "English source",
    "Vietnamese draft",
    "Translation status",
}
TAG_RE = re.compile(r"<(/?)(size|color)(?:\s*=\s*[^>]+)?>", re.IGNORECASE)


def check_tag_balance(value: str) -> bool:
    stack: list[str] = []
    for match in TAG_RE.finditer(value):
        closing, tag = match.group(1), match.group(2).lower()
        if closing:
            if not stack or stack[-1] != tag:
                return False
            stack.pop()
        else:
            stack.append(tag)
    return not stack


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python tools/validate_translation.py <csv-path>")
        return 2

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"ERROR: CSV not found: {path}")
        return 2

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            columns = set(reader.fieldnames or [])
            missing = REQUIRED_COLUMNS - columns
            if missing:
                print("ERROR: missing columns: " + ", ".join(sorted(missing)))
                return 1
            rows = list(reader)
    except (UnicodeDecodeError, csv.Error) as exc:
        print(f"ERROR: cannot parse CSV: {exc}")
        return 1

    ids = [row["String ID"].strip() for row in rows]
    duplicates = [key for key, count in Counter(ids).items() if key and count > 1]
    blank_ids = sum(not key for key in ids)
    blank_translations = [
        row for row in rows if not (row["Vietnamese draft"] or "").strip()
    ]
    unbalanced = [
        row["String ID"]
        for row in rows
        if (row["Vietnamese draft"] or "").strip()
        and not check_tag_balance(row["Vietnamese draft"])
    ]

    print(f"Rows: {len(rows)}")
    print(f"Unique IDs: {len(set(ids))}")
    print(f"Blank IDs: {blank_ids}")
    print(f"Blank Vietnamese cells: {len(blank_translations)}")
    print(f"Unbalanced <size>/<color> tags: {len(unbalanced)}")

    errors = []
    if blank_ids:
        errors.append(f"{blank_ids} rows have an empty String ID")
    if duplicates:
        errors.append(f"{len(duplicates)} duplicate String ID values")
        print("Duplicate examples: " + ", ".join(duplicates[:10]))
    if unbalanced:
        errors.append(f"{len(unbalanced)} translated rows have unbalanced rich-text tags")
        print("Tag examples: " + ", ".join(unbalanced[:10]))

    # Blank text cells can be valid for technical references; report, do not fail.
    if blank_translations:
        print("NOTE: blank cells must be reviewed as technical references, not assumed translated.")

    if errors:
        print("VALIDATION FAILED: " + "; ".join(errors))
        return 1

    print("CSV structure validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
