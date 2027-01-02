"""Fail closed on unreviewed public game files before staging Pages.

V355 is the exact three-act pack inspected on 2027-01-02: acts 1-1 to 1-3,
nine rooms, no later-chapter backgrounds, objects or mini-game art. Farm, voyage and
Busanpo code was removed; other later-game scripts are still inside. The pack is over
GitHub's 100 MB file limit, so it is stored in three parts; the hash is of the joined pack. Replace hashes only after
independent examination of the next actual export.
"""
import hashlib
import json
import sys
from pathlib import Path

ALLOWED_PCK_SHA256 = "f36369a8f75c4af6c06f8de9c0f2863ec5d1f60307b286da9e4e5bb2bd90e77a"
ALLOWED_WASM_SHA256 = "fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0"
SCOPE = "Chapter 1, acts 1–3, 9 rooms, 4 selectable languages (ko, en, zh_CN, zh_TW; six more listed as TBD), opening included (web-sized)"
SITE_FILES = {".nojekyll", "index.html"} | {
    "hansan-demo/" + name for name in (
        ".nojekyll", "RELEASE.json", "index.apple-touch-icon.png",
        "index.audio.position.worklet.js", "index.audio.worklet.js", "index.html",
        "index.icon.png", "index.js", "index.pck.part0", "index.pck.part1", "index.pck.part2", "index.png", "index.wasm",
    )
}
# Existing QA scripts are repository metadata, not Pages content.
METADATA_FILES = {
    ".github/scripts/mn-b44-live-web-smoke.mjs",
    ".github/scripts/mn_browser_full_smoke.py",
    ".github/scripts/mn_make_public_demo_from_pack.gd",
    ".github/scripts/mn_pck_inspect.gd",
    ".github/scripts/verify_public_hansan.py",
    ".github/workflows/deploy-hansan-v178.yml",
    ".github/workflows/mn-b44-browser-full-smoke.yml",
    ".github/workflows/mn-b44-live-browser-qa.yml",
    ".github/workflows/mn-public-demo-pck-probe.yml",
    ".github/workflows/v120-live-audio-smoke.yml",
}
def check(root):
    files = set()
    for p in root.iterdir():
        if p.name == ".git":
            continue
        for entry in (p, *p.rglob("*")) if p.is_dir() else (p,):
            rel = entry.relative_to(root).as_posix()
            if entry.is_symlink():
                raise SystemExit(f"Unexpected symlink: {rel}")
            if entry.is_file():
                files.add(rel)
            elif not entry.is_dir():
                raise SystemExit(f"Unexpected entry: {rel}")
    extra = files - SITE_FILES - METADATA_FILES
    if extra:
        raise SystemExit(f"Unreviewed public files: {sorted(extra)}")
    missing = SITE_FILES - files
    if missing:
        raise SystemExit(f"Missing reviewed public files: {sorted(missing)}")
    demo = root / "hansan-demo"
    manifest = json.loads((demo / "RELEASE.json").read_text(encoding="utf-8"))
    if (manifest.get("build"), manifest.get("type"), manifest.get("source_commit"), manifest.get("scope")) != ("V355", "demo", "c5ea1a18", SCOPE):
        raise SystemExit("Unexpected public release manifest")
    for name, expected, label in (
        ("index.pck", ALLOWED_PCK_SHA256, "pck"),
        ("index.wasm", ALLOWED_WASM_SHA256, "wasm"),
    ):
        data = b"".join(p.read_bytes() for p in ([demo / f"{name}.part0", demo / f"{name}.part1", demo / f"{name}.part2"] if label == "pck" else [demo / name]))
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected or manifest.get(label + "_sha256") != expected or manifest.get(label + "_bytes") != len(data):
            raise SystemExit(f"Unreviewed or inconsistent {name}")
    if "hansan-loading" not in (demo / "index.html").read_text(encoding="utf-8"):
        raise SystemExit("Loading screen missing from index.html")
    print("PUBLIC_V355_BASELINE_OK: exact reviewed PCK/WASM, three-act manifest, no additional files")
if __name__ == "__main__":
    check(Path(sys.argv[1]))
