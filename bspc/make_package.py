#!/usr/bin/env python3
"""Zip the BSPC submission package for upload.

The host has no `zip`, so the archive is built with zipfile. Entries sit under a
single top-level folder, and every file is read back out of the finished archive
and compared with its source byte for byte: an archive that opens but carries a
truncated file is worse than no archive.

Run:  python3 bspc/make_package.py
Writes: BSPC_Submission_Package.zip
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = HERE / "submission"
OUT = ROOT / "BSPC_Submission_Package.zip"
ARCNAME = "BSPC_Submission"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    if not SRC.exists():
        raise SystemExit("no bspc/submission: run bspc/build_bspc.py first")

    files = sorted(p for p in SRC.rglob("*") if p.is_file())
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            z.write(p, f"{ARCNAME}/{p.relative_to(SRC).as_posix()}")

    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f"corrupt entry: {bad}")
        names = set(z.namelist())
        for p in files:
            name = f"{ARCNAME}/{p.relative_to(SRC).as_posix()}"
            if name not in names:
                raise SystemExit(f"missing from archive: {name}")
            if sha(z.read(name)) != sha(p.read_bytes()):
                raise SystemExit(f"content mismatch: {name}")

    print(f"{OUT.name}  {OUT.stat().st_size / 1024 / 1024:.1f} MB  {len(files)} files")
    for p in files:
        print(f"  {p.relative_to(SRC).as_posix()}")


if __name__ == "__main__":
    main()
