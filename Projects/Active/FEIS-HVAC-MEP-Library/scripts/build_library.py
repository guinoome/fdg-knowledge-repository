#!/usr/bin/env python3
"""Check the library and build its versioned pack.

  python scripts/build_library.py            check only
  python scripts/build_library.py --write    also write content/dist

A published version is never overwritten with different content: raise pack_version in
content/library.json first. The newest three packs stay online: version 0.3.0 of the Master Plumber
Reviewer, the last app that shows the library, may still download them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import library  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args(argv)
    root = Path(args.root)
    try:
        lib = library.load(root)
    except (library.ContentError, OSError, ValueError) as e:
        print(f"ERROR {e}")
        return 1
    errors = library.validate(lib)
    for e in errors: print(f"ERROR {e}")
    if errors:
        print(f"{len(errors)} errors; nothing written")
        return 1
    pack = library.build(lib)
    data = library.canonical(pack)
    manifest = library.manifest_for(pack, data)
    count = lambda k: sum(len(i[k]) for i in lib["items"])  # noqa: E731
    print(f"OK: {len(lib['items'])} items, {count('tools')} calculators, {count('registers')} trackers, {count('checklists')} checklists, "
          f"{sum(len(i['checks']) for i in lib['items'])} example checks, {len(data):,} bytes")
    if not args.write: return 0
    dist = root / "content" / "dist"
    dist.mkdir(parents=True, exist_ok=True)
    target = dist / manifest["pack_file"]
    if target.exists() and target.read_bytes() != data:
        print(f"ERROR {target.name} is already published with different content; raise pack_version")
        return 1
    target.write_bytes(data)
    (dist / "manifest.json").write_bytes(library.canonical(manifest))
    for old in sorted(dist.glob("library-v*.json"), key=lambda p: int(p.stem[9:]))[:-3]: old.unlink()
    print(f"wrote {target.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
