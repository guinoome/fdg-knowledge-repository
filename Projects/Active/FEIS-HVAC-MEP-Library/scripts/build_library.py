#!/usr/bin/env python3
"""Check the library and build the pack the app downloads.

  python scripts/build_library.py            check only
  python scripts/build_library.py --write    also write content/dist and the copy built into the app

A published version is never overwritten with different content: raise pack_version in
content/library.json first. The newest three packs stay online for phones that are mid-update.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import library  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APP_ASSETS = ROOT.parent / "FEIS-Master-Plumber-Reviewer" / "app" / "src" / "main" / "assets" / "library"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--assets", default=str(APP_ASSETS))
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
    assets = Path(args.assets)
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "library.json").write_bytes(data)
    (assets / "manifest.json").write_bytes(library.canonical(manifest))
    print(f"wrote {target.name} and the app copy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
