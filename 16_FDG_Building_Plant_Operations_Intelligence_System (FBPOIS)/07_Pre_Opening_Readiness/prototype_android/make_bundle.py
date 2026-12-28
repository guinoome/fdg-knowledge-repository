"""Stamps a new prototype build. Phones offer the update once the result is pushed.

usage: make_bundle.py VERSION "what changed"    writes app-bundle.json with the next build number
       make_bundle.py --check                   fails if a file changed after the last stamp
"""
import hashlib
import json
import pathlib
import sys

WEB = pathlib.Path(__file__).resolve().parent.parent / "prototype_pre-opening"
MANIFEST = WEB / "app-bundle.json"


def files():
    paths = [WEB / "index.html", WEB / "styles.css", *(WEB / "src").glob("*.js"), *(WEB / "icons").glob("*")]
    out = []
    for p in sorted(paths):
        body = p.read_bytes()
        if b"\r\n" in body:
            sys.exit(f"{p.name} has Windows line endings; GitHub serves it without them, so the checksum would never match")
        out.append({"path": p.relative_to(WEB).as_posix(), "sha256": hashlib.sha256(body).hexdigest()})
    return out


def main():
    old = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {"build": 0, "files": []}
    if sys.argv[1:] == ["--check"]:
        if old["files"] != files():
            sys.exit("app-bundle.json is out of date; run make_bundle.py before pushing")
        print(f"build {old['build']} matches its {len(old['files'])} files")
        return
    version, notes = sys.argv[1:]
    text = json.dumps({"build": old["build"] + 1, "version": version, "notes": notes, "files": files()}, indent=1, ensure_ascii=False) + "\n"
    try:
        MANIFEST.write_bytes(text.encode("utf-8"))
        written = MANIFEST.read_bytes() == text.encode("utf-8")
    except OSError:
        written = False
    if not written:
        # Windows Controlled Folder Access stops Python writing under Documents.
        print(text)
        sys.exit("could not write app-bundle.json; save the text above as that file")
    print(f"stamped build {old['build'] + 1}, {len(files())} files")


main()
