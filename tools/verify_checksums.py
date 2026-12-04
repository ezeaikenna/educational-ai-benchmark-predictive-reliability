#!/usr/bin/env python3
"""Verify SHA256SUMS.txt and/or SHA256_MANIFEST.csv in this package root."""
from pathlib import Path
import argparse
import csv
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", choices=("both", "text", "csv"), default="both")
    args = parser.parse_args()
    failures = []
    checks = 0

    if args.manifest in ("both", "text"):
        manifest = ROOT / "SHA256SUMS.txt"
        if not manifest.exists():
            failures.append("Missing SHA256SUMS.txt")
        else:
            for line in manifest.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                expected, relative_path = line.split(None, 1)
                relative_path = relative_path.lstrip("* ")
                target = ROOT / relative_path
                checks += 1
                if not target.is_file() or sha(target) != expected:
                    failures.append(f"TEXT mismatch/missing: {relative_path}")

    if args.manifest in ("both", "csv"):
        manifest = ROOT / "SHA256_MANIFEST.csv"
        if not manifest.exists():
            failures.append("Missing SHA256_MANIFEST.csv")
        else:
            with manifest.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                required = {"path", "sha256"}
                if not reader.fieldnames or not required.issubset(reader.fieldnames):
                    failures.append("CSV manifest must contain path and sha256 columns")
                else:
                    size_column = "size_bytes" if "size_bytes" in reader.fieldnames else (
                        "bytes" if "bytes" in reader.fieldnames else None
                    )
                    if size_column is None:
                        failures.append("CSV manifest must contain size_bytes (or legacy bytes)")
                    for row in reader:
                        relative_path = row["path"]
                        target = ROOT / relative_path
                        checks += 1
                        if not target.is_file():
                            failures.append(f"CSV missing: {relative_path}")
                            continue
                        if size_column is not None and target.stat().st_size != int(row[size_column]):
                            failures.append(f"CSV size mismatch: {relative_path}")
                        if sha(target) != row["sha256"]:
                            failures.append(f"CSV hash mismatch: {relative_path}")

    print(f"Checks evaluated: {checks}")
    if failures:
        print("FAIL")
        print("\n".join(failures))
        return 1
    print("PASS: all listed files match the requested manifest(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
