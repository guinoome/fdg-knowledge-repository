"""Builds the signed APK with the Android SDK's own tools. No Gradle, so it runs on a PC with little free memory.

usage: build_apk.py OUTDIR KEYSTORE.p12 PASSWORD_FILE [--as-build N] [--test-source URL]
For tests only: --as-build packs the screens as if they were build N, to update from an old version;
--test-source takes updates from a local http address instead of GitHub.
Needs JAVA_HOME (JDK 17+) and ANDROID_HOME with platform 35 and build-tools 35.0.0.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

VERSION_CODE, VERSION_NAME = "1", "1.0"
HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent / "prototype_pre-opening"
EXE = ".exe" if os.name == "nt" else ""
JAVA = pathlib.Path(os.environ["JAVA_HOME"]) / "bin"
SDK = pathlib.Path(os.environ["ANDROID_HOME"])
TOOLS = SDK / "build-tools" / "35.0.0"
PLATFORM = SDK / "platforms" / "android-35" / "android.jar"


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    out, key, password = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
    as_build = int(sys.argv[sys.argv.index("--as-build") + 1]) if "--as-build" in sys.argv else None
    run(sys.executable, HERE / "make_bundle.py", "--check")

    # Work outside the repository: its path is too long for the Android tools on Windows.
    work = out / "work"
    shutil.rmtree(work, ignore_errors=True)
    (work / "classes").mkdir(parents=True)
    shutil.copytree(HERE / "res", work / "res")
    for f in [HERE / "AndroidManifest.xml", *HERE.glob("*.java")]:
        shutil.copy(f, work)
    bundle = json.loads((WEB / "app-bundle.json").read_text("utf-8"))
    for f in bundle["files"]:
        target = work / "assets" / "www" / f["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(WEB / f["path"], target)
    if as_build is not None:
        bundle.update(build=as_build, version=f"test-{as_build}")
    if "--test-source" in sys.argv:
        url = sys.argv[sys.argv.index("--test-source") + 1]
        values, manifest = work / "res" / "values" / "values.xml", work / "AndroidManifest.xml"
        values.write_text(re.sub(r"<item>https://[^<]*</item>", f"<item>{url}</item>", values.read_text("utf-8")), "utf-8")
        manifest.write_text(manifest.read_text("utf-8").replace('usesCleartextTraffic="false"', 'usesCleartextTraffic="true"'), "utf-8")
    (work / "assets" / "www" / "app-bundle.json").write_text(json.dumps(bundle, ensure_ascii=False), "utf-8")

    run(TOOLS / f"aapt2{EXE}", "compile", "--dir", work / "res", "-o", work / "res.zip")
    run(TOOLS / f"aapt2{EXE}", "link", "-I", PLATFORM, "--manifest", work / "AndroidManifest.xml", "-A", work / "assets",
        "--java", work / "gen", "--min-sdk-version", "26", "--target-sdk-version", "35",
        "--version-code", VERSION_CODE, "--version-name", VERSION_NAME, "-o", work / "app.apk", work / "res.zip")
    sources = [*work.glob("*.java"), *(work / "gen").rglob("*.java")]
    run(JAVA / f"javac{EXE}", "-J-Xmx256m", "-nowarn", "-Xlint:-options", "-source", "8", "-target", "8", "-encoding", "utf-8",
        "-bootclasspath", PLATFORM, "-d", work / "classes", *sources)
    run(JAVA / f"java{EXE}", "-Xmx512m", "-cp", TOOLS / "lib" / "d8.jar", "com.android.tools.r8.D8", "--release", "--min-api", "26",
        "--lib", PLATFORM, "--output", work, *(work / "classes").rglob("*.class"))
    with zipfile.ZipFile(work / "app.apk") as linked, zipfile.ZipFile(work / "full.apk", "w") as z:
        for entry in linked.infolist():
            z.writestr(entry.filename, linked.read(entry), entry.compress_type)
        z.write(work / "classes.dex", "classes.dex", zipfile.ZIP_DEFLATED)
    run(TOOLS / f"zipalign{EXE}", "-f", "4", work / "full.apk", work / "aligned.apk")

    apk = out / f"FBPOIS-PreOpening-{VERSION_NAME}.apk"
    signer = [JAVA / f"java{EXE}", "-Xmx256m", "-jar", TOOLS / "lib" / "apksigner.jar"]
    run(*signer, "sign", "--ks", key, "--ks-type", "PKCS12", "--ks-pass", f"file:{password}",
        "--v1-signing-enabled", "false", "--v2-signing-enabled", "true", "--v3-signing-enabled", "true", "--out", apk, work / "aligned.apk")
    run(*signer, "verify", "--verbose", "--print-certs", "--min-sdk-version", "26", apk)
    print(apk, apk.stat().st_size, "bytes, screens build", bundle["build"])


main()
