#!/usr/bin/env python3
"""Validate an extracted Dave the Diver localization CSV."""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

REQUIRED = {"String ID", "English source", "Vietnamese draft", "Translation status"}
PAIRED_TAGS = {"size", "color", "i", "b", "u", "s"}
TAG = re.compile(r"<\\s*(/?)\\s*([A-Za-z][A-Za-z0-9_-]*)(?:\\s*=\\s*[^<>]*?)?\\s*(/?)>", re.I)
PLACEHOLDER_PATTERNS = (
    re.compile(r"\\{[^{}]+\\}"),
    re.compile(r"%[0-9.]*[sdif]"),
    re.compile(r"<JUDGEMENT>", re.I),
)


def paired_tag_errors(text: str) -> list[str]:
    stack: list[str] = []
    errors: list[str] = []
    for match in TAG.finditer(text):
        closing, raw_name, self_closing = match.groups()
        name = raw_name.lower()
        if name not in PAIRED_TAGS:
            continue
        if self_closing:
            errors.append(f"paired tag {name} must not be self-closing")
        elif closing:
            if stack and stack[-1] == name:
                stack.pop()
            else:
                errors.append(f"unexpected closing </{name}>")
        else:
            stack.append(name)
    if stack:
        errors.append("unclosed tags: " + ", ".join(stack))
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python validate_translation.py <csv>")
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"ERROR: file not found: {path}")
        return 2
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
                print("ERROR: CSV is missing required columns.")
                print("Required: " + ", ".join(sorted(REQUIRED)))
                print("Found: " + ", ".join(reader.fieldnames or []))
                return 1
            rows = list(reader)
    except (UnicodeDecodeError, csv.Error) as exc:
        print(f"ERROR: cannot read CSV: {exc}")
        return 1

    ids = [row["String ID"].strip() for row in rows]
    duplicates = [key for key, count in Counter(ids).items() if key and count > 1]
    empty_ids = sum(not key for key in ids)
    empty_translations = [row for row in rows if not row["Vietnamese draft"].strip()]
    bad_tags: list[tuple[str, list[str]]] = []
    newline_mismatch: list[str] = []
    placeholder_mismatch: list[str] = []

    for row in rows:
        sid = row["String ID"]
        src = row["English source"]
        dst = row["Vietnamese draft"]
        if not dst.strip():
            continue
        errors = paired_tag_errors(dst)
        if errors:
            bad_tags.append((sid, errors))
        if "\\n" in dst or "\\r" in dst:
            newline_mismatch.append(sid)
        if (src.count(r"\\n"), src.count(r"\\r")) != (dst.count(r"\\n"), dst.count(r"\\r")):
            newline_mismatch.append(sid)
        for pattern in PLACEHOLDER_PATTERNS:
            if pattern.findall(src) != pattern.findall(dst):
                placeholder_mismatch.append(sid)
                break

    print(f"Rows: {len(rows)}")
    print(f"Unique non-empty IDs: {len(set(value for value in ids if value))}")
    print(f"Empty translation cells: {len(empty_translations)}")
    print(f"Unbalanced paired rich-text tags: {len(bad_tags)}")
    print(f"Escaped newline mismatches: {len(set(newline_mismatch))}")
    print(f"Placeholder mismatches: {len(set(placeholder_mismatch))}")

    failures = []
    if empty_ids:
        failures.append(f"{empty_ids} empty IDs")
    if duplicates:
        failures.append(f"{len(duplicates)} duplicate IDs")
    if bad_tags:
        failures.append(f"{len(bad_tags)} rows with unbalanced paired tags")
    if newline_mismatch:
        failures.append(f"{len(set(newline_mismatch))} rows with newline representation mismatches")
    if placeholder_mismatch:
        failures.append(f"{len(set(placeholder_mismatch))} rows with placeholder mismatches")
    if failures:
        print("VALIDATION FAILED: " + "; ".join(failures))
        return 1
    if empty_translations:
        print("NOTE: empty cells remain; confirm they are technical ID references before reinjection.")
    print("VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
