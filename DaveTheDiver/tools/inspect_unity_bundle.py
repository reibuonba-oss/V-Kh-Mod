#!/usr/bin/env python3
"""Inspect UnityFS bundles and export TextAssets without modifying the source bundle."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


def read_unityfs_header(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()[:256]
    signature_end = raw.find(b"\0")
    if signature_end < 0:
        raise ValueError("Missing UnityFS signature terminator")
    signature = raw[:signature_end].decode("ascii", "replace")
    if signature != "UnityFS":
        raise ValueError(f"Expected UnityFS bundle, found {signature!r}")
    version_start = signature_end + 1
    format_version = int.from_bytes(raw[version_start:version_start + 4], "big")
    cursor = version_start + 4

    def read_cstring(data: bytes, start: int) -> tuple[str, int]:
        end = data.find(b"\0", start)
        if end < 0:
            raise ValueError("Incomplete UnityFS header string")
        return data[start:end].decode("utf-8", "replace"), end + 1

    player_version, cursor = read_cstring(raw, cursor)
    engine_version, cursor = read_cstring(raw, cursor)
    return {
        "signature": signature,
        "format_version": format_version,
        "player_version": player_version,
        "engine_version": engine_version,
    }


def safe_name(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")
    return value[:100] or "unnamed"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--output", type=Path, default=Path("bundle-inspection"))
    args = parser.parse_args()

    if not args.bundle.is_file():
        print(f"ERROR: bundle not found: {args.bundle}", file=sys.stderr)
        return 2

    try:
        header = read_unityfs_header(args.bundle)
        import UnityPy
        env = UnityPy.load(str(args.bundle))
    except Exception as exc:
        print(f"ERROR: cannot load Unity bundle: {exc}", file=sys.stderr)
        return 1

    dump_dir = args.output / "textassets"
    dump_dir.mkdir(parents=True, exist_ok=True)
    inventory: list[dict[str, Any]] = []
    type_counts: dict[str, int] = {}

    for obj in env.objects:
        type_name = getattr(getattr(obj, "type", None), "name", "Unknown")
        type_counts[type_name] = type_counts.get(type_name, 0) + 1
        if type_name != "TextAsset":
            continue
        try:
            data = obj.read()
            name = str(getattr(data, "m_Name", "unnamed"))
            script = getattr(data, "m_Script", b"")
            if isinstance(script, str):
                payload = script.encode("utf-8", "surrogateescape")
            else:
                payload = bytes(script)
            path_id = int(getattr(obj, "path_id", 0))
            filename = f"{path_id}_{safe_name(name)}.txt"
            (dump_dir / filename).write_bytes(payload)
            inventory.append({
                "name": name,
                "path_id": path_id,
                "filename": filename,
                "byte_length": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "assets_file": str(getattr(getattr(obj, "assets_file", None), "name", "")),
            })
        except Exception as exc:
            inventory.append({
                "path_id": int(getattr(obj, "path_id", 0)),
                "error": str(exc),
            })

    report = {
        "source_bundle": args.bundle.name,
        "source_bundle_sha256": hashlib.sha256(args.bundle.read_bytes()).hexdigest(),
        "unityfs_header": header,
        "unitypy_version": getattr(UnityPy, "__version__", "unknown"),
        "object_type_counts": type_counts,
        "textasset_count": len(inventory),
        "textassets": inventory,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "inventory.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({
        "unityfs_header": header,
        "object_count": sum(type_counts.values()),
        "textasset_count": len(inventory),
        "inventory": str(args.output / "inventory.json"),
        "textasset_dump": str(dump_dir),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
