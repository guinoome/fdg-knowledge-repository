"""Stamps a new version of the screens. Phones offer the update once the result is pushed.

usage: make_bundle.py "what changed"    writes web/app-bundle.json with the next build number
       make_bundle.py --check           fails if a file changed after the last stamp
The version comes from web/src/ui/report.js, the only place it is written down.
"""
import hashlib
import json
import pathlib
import re
import sys

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"
MANIFEST = WEB / "app-bundle.json"


def version():
    return re.search(r"export const VERSION = '([\d.]+)'", (WEB / "src/ui/report.js").read_text("utf-8")).group(1)


def files():
    out = []
    for p in sorted(WEB.rglob("*")):
        if not p.is_file() or p == MANIFEST:
            continue
        body = p.read_bytes()
        if b"\r\n" in body:
            sys.exit(f"{p.name} has Windows line endings; GitHub serves it without them, so the checksum would never match")
        out.append({"path": p.relative_to(WEB).as_posix(), "sha256": hashlib.sha256(body).hexdigest()})
    return sorted(out, key=lambda f: f["path"])


def main():
    old = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {"build": 0, "version": "", "files": []}
    if sys.argv[1:] == ["--check"]:
        if (old["files"], old["version"]) != (files(), version()):
            sys.exit("web/app-bundle.json is out of date; run make_bundle.py before pushing")
        print(f"build {old['build']}, version {old['version']}, matches its {len(old['files'])} files")
        return
    (notes,) = sys.argv[1:]
    new = {"build": old["build"] + 1, "version": version(), "notes": notes, "files": files()}
    MANIFEST.write_bytes((json.dumps(new, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    print(f"stamped build {new['build']}, version {new['version']}, {len(new['files'])} files")


main()
