"""Gate Pages uploads on the bytes of the reviewed public Hansan demo."""

import hashlib
import sys
from pathlib import Path

ALLOWED_PCK_SHA256 = "a7a2a9633016b36c72d6635188f36e933c96567eb0f9574ed183d492c806552b"
FORBIDDEN = ("hansan-test", "hansan-cjk-qa",
             ".github/hansan-v189-release-patches", ".github/hansan-v190-release-patches")

OFFLINE_WEB_BUILDS = ("myeongnyang-demo", "myeongnyang-test", "noryang-demo", "noryang-test", "hike-test")

root = Path(sys.argv[1])
for relative in OFFLINE_WEB_BUILDS:
    if (root / relative).exists():
        raise SystemExit(f"Retired web build path present: {relative}")
for relative in FORBIDDEN:
    if (root / relative).exists():
        raise SystemExit(f"Private Hansan build path present: {relative}")
pack = root / "hansan-demo" / "index.pck"
with pack.open("rb") as stream:
    if hashlib.file_digest(stream, "sha256").hexdigest() != ALLOWED_PCK_SHA256:
        raise SystemExit("Hansan pack has not passed public-scope content review")
for path in root.rglob("*.pck"):
    if "hansan" in path.relative_to(root).as_posix().casefold() and path != pack:
        raise SystemExit(f"Unexpected Hansan pack: {path}")
