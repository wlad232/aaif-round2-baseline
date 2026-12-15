#!/usr/bin/env python3
"""Check the Round 2 records index against the files it names.

The index is the maintainer's list of records a reader can check. A record
that is not in the index is invisible; an index entry whose file changed
digest is worse than invisible. This script fails on both.

Usage:
    python3 scripts/check_index.py

Exit code 0 when the index is complete and every digest matches.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "records" / "index.json"
SHA = re.compile(r"^[0-9a-f]{64}$")
REV = re.compile(r"^[0-9a-f]{40}$")
STATES = {"pending_author_confirmation", "confirmed", "withdrawn"}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []
    if not INDEX.exists():
        print("FAIL records/index.json: missing")
        return 1
    try:
        index = json.loads(INDEX.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"FAIL records/index.json: {exc}")
        return 1

    if index.get("schema_version") != "aaif-aad-records-index/0.1":
        fail(errors, "schema_version: must be aaif-aad-records-index/0.1")
    updated = index.get("updated_at", "")
    try:
        date.fromisoformat(updated)
    except ValueError:
        fail(errors, "updated_at: must be an ISO-8601 date")

    entries = index.get("entries")
    if not isinstance(entries, list) or not entries:
        fail(errors, "entries: must be a non-empty list")
        entries = []

    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for position, entry in enumerate(entries):
        where = f"entries[{position}]"
        if not isinstance(entry, dict):
            fail(errors, f"{where}: not an object")
            continue
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            fail(errors, f"{where}.id: required")
        elif entry_id in seen_ids:
            fail(errors, f"{where}.id: duplicate {entry_id}")
        else:
            seen_ids.add(entry_id)

        if entry.get("kind") not in {"case", "statement"}:
            fail(errors, f"{where}.kind: must be case or statement")
        if entry.get("state") not in STATES:
            fail(errors, f"{where}.state: must be one of {sorted(STATES)}")
        if not isinstance(entry.get("revision"), str) or not REV.match(entry["revision"]):
            fail(errors, f"{where}.revision: must be a 40-character lowercase hex commit")
        if entry.get("validated_against") not in {
            "aaif-aad-case-record/0.3",
            "aaif-aad-case-record/0.3.1",
        }:
            fail(errors, f"{where}.validated_against: must name a current schema revision (0.3 or 0.3.1)")

        rel = entry.get("path")
        if not isinstance(rel, str) or not rel.startswith("records/"):
            fail(errors, f"{where}.path: must be a path under records/")
            continue
        if rel in seen_paths:
            fail(errors, f"{where}.path: duplicate {rel}")
        seen_paths.add(rel)
        target = ROOT / rel
        if not target.exists():
            fail(errors, f"{where}.path: file does not exist: {rel}")
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        declared = entry.get("sha256")
        if not isinstance(declared, str) or not SHA.match(declared):
            fail(errors, f"{where}.sha256: must be a 64-character lowercase hex digest")
        elif actual != declared:
            fail(errors, f"{where}.sha256: mismatch for {rel}: index {declared[:12]}…, file {actual[:12]}…")

    on_disk = {
        str(p.relative_to(ROOT))
        for p in (ROOT / "records").glob("*/*.json")
        if p.name != "index.json"
    }
    for missing_entry in sorted(on_disk - seen_paths):
        fail(errors, f"unindexed record: {missing_entry}")

    if errors:
        print("FAIL records/index.json")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"OK   records/index.json ({len(entries)} entries, {len(on_disk)} record files, all digests match)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
