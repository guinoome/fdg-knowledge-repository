#!/usr/bin/env python3
"""Build the content pack and manifest for one channel.

Validation must pass first. Writes:
  content/dist/<channel>/pack-v<N>.json   the denormalized pack the app imports
  content/dist/<channel>/manifest.json    version, SHA-256, size and counts
and, with --bundle, copies both into the app's assets so the APK ships them.

Refuses to overwrite a published pack version with different content: change
content/release.json pack_version first.

With --keep N, only the newest N pack files stay in the channel folder (the app downloads
the one named in the manifest; one or two older files cover a phone that is mid-update).

Usage: python scripts/build_pack.py --channel preview [--bundle] [--keep N] [--root PATH]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpr_content as mc  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--channel", choices=sorted(mc.CHANNEL_STATUSES), required=True)
    parser.add_argument("--bundle", action="store_true", help="also copy into app/src/main/assets/content")
    parser.add_argument("--keep", type=int, default=0, help="keep only the newest N pack files (0 keeps all)")
    args = parser.parse_args(argv)
    root = Path(args.root)
    content = mc.load_content(root)
    report = mc.validate(content)
    if not report.ok:
        for e in report.errors:
            print(f"ERROR {e}")
        print("build refused: validation failed")
        return 1

    pack = mc.build_pack(content, args.channel)
    count = pack["stats"]["question_count"]
    if count == 0:
        print(f"channel {args.channel}: no questions are eligible yet; nothing written")
        return 0
    data = mc.canonical_bytes(pack)
    digest = mc.sha256_hex(data)
    version = pack["pack_version"]
    out_dir = root / "content" / "dist" / args.channel
    out_dir.mkdir(parents=True, exist_ok=True)
    pack_name = f"pack-v{version}.json"
    pack_path = out_dir / pack_name
    if pack_path.exists() and mc.sha256_hex(pack_path.read_bytes()) != digest:
        print(f"build refused: {pack_path.relative_to(root)} already exists with different content. "
              "Increase pack_version in content/release.json.")
        return 1
    manifest = {
        "format": mc.FORMAT_NAME,
        "format_version": mc.FORMAT_VERSION,
        "channel": args.channel,
        "pack_version": version,
        "released_at": pack["released_at"],
        "min_app_version_code": pack["min_app_version_code"],
        "pack_file": pack_name,
        "sha256": digest,
        "size_bytes": len(data),
        "question_count": count,
    }
    pack_path.write_bytes(data)
    (out_dir / "manifest.json").write_bytes(mc.canonical_bytes(manifest))
    print(json.dumps(manifest, indent=1))
    print(f"stats: {json.dumps(pack['stats'])}")
    if args.keep > 0:
        packs = sorted(out_dir.glob("pack-v*.json"), key=lambda p: int(p.stem.removeprefix("pack-v")))
        for old in packs[:-args.keep]:
            old.unlink()
            print(f"removed old pack {old.name}")
    if args.bundle:
        assets = root / "app" / "src" / "main" / "assets" / "content"
        assets.mkdir(parents=True, exist_ok=True)
        (assets / "pack.json").write_bytes(data)
        (assets / "manifest.json").write_bytes(mc.canonical_bytes(manifest))
        print(f"bundled into {assets.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
