#!/usr/bin/env python3
"""Normalize physical line breaks in the Vietnamese CSV column to escaped markers."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

COLUMN = "Vietnamese draft"


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python normalize_newlines.py <input.csv> <output.csv>")
        return 2
    source, destination = map(Path, sys.argv[1:])
    if not source.is_file():
        print(f"ERROR: input not found: {source}")
        return 2
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or COLUMN not in reader.fieldnames:
                print(f"ERROR: required column not found: {COLUMN}")
                return 1
            rows = list(reader)
            fieldnames = list(reader.fieldnames)
    except (UnicodeDecodeError, csv.Error) as exc:
        print(f"ERROR: cannot read input CSV: {exc}")
        return 1

    changed = 0
    for row in rows:
        value = row[COLUMN]
        normalized = value.replace("\\r\\n", r"\\r\\n").replace("\\n", r"\\n").replace("\\r", r"\\r")
        if normalized != value:
            changed += 1
        row[COLUMN] = normalized

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Rows read: {len(rows)}")
    print(f"Vietnamese cells normalized: {changed}")
    print(f"Output: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
