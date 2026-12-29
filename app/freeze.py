"""Freeze a citable copy of the live app, so that what a paper cites does not move.

The app under `app/clamp_live/` keeps changing: new knobs, new cells, corrected captions. A preprint
that cites it as an interactive figure must point at a build that stays as it was on the day of
submission. This script copies the app into `app/frozen/<name>/`, writes a manifest with the commit
it was cut from and the SHA-256 of every file, and puts a banner at the top of the copy's page
saying that it is frozen and where the living version is.

    python app/freeze.py v1                 # cut app/frozen/v1 from the current app
    python app/freeze.py v1 --force         # cut it again over an existing copy
    python app/freeze.py v1 --check         # verify a frozen copy against its manifest

A frozen copy is never edited afterwards: to correct something, cut a new one under a new name and
cite that. `--check` is what tells you whether an existing copy has been touched; it is also run by
tests/test_frozen_app.py for every copy in `app/frozen/`.
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

APP = Path(__file__).resolve().parent / "clamp_live"
FROZEN = Path(__file__).resolve().parent / "frozen"
FILES = ["index.html", "sim.js", "worker.js", "data.json"]
MANIFEST = "MANIFEST.json"
MARK = "<!-- frozen-build-banner -->"

# What the copy is, in the words the preprint uses. The validation figures come from notebook entry
# M3 and from benchmarks/sub_vs_brain.csv.
WHAT_IT_IS = (
    "A frozen build of the live model: the 620-neuron taste sub-circuit of FlyWire FAFB v783 plus "
    "23 modulatory cells, an emulator validated against the whole brain over 166 conditions "
    "(r >= 0.996, mean error about 1 Hz, maximum 4.3 Hz)."
)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=APP.parents[1])
    return r.stdout.strip() if r.returncode == 0 else ""


def banner(name: str, commit: str, cut: str) -> str:
    """A bar at the top of the frozen page. Plain HTML, no dependency on the app's own styles."""
    return (
        f'{MARK}\n<div style="background:#1d2b3a;color:#e8eef5;font:500 14px Inter,system-ui,sans-serif;'
        'padding:10px 14px;line-height:1.5;border-bottom:1px solid #2f4257">'
        f'<b>Frozen build {name}</b>, cut on {cut} from commit <code>{commit[:12]}</code>. '
        'It does not change, so that what a paper cites stays as it was. '
        'The version that keeps changing is <a href="../../clamp_live/index.html" '
        'style="color:#7fb3e8">the live app</a>.</div>'
    )


def cut(name: str, force: bool) -> int:
    dst = FROZEN / name
    if dst.exists() and not force:
        print(f"{dst} exists already; a frozen copy is not edited. Use a new name, or --force.", file=sys.stderr)
        return 1
    commit = git("rev-parse", "HEAD") or "unknown"
    dirty = git("status", "--porcelain")
    if dirty:
        print("The working tree has uncommitted changes: commit them first, so the manifest's commit "
              "really describes what is being frozen.", file=sys.stderr)
        return 1
    dst.mkdir(parents=True, exist_ok=True)
    cut_on = date.today().isoformat()
    for f in FILES:
        shutil.copy(APP / f, dst / f)
    page = (dst / "index.html").read_text()
    page = re.sub(rf"{MARK}.*?</div>", "", page, flags=re.S)  # in case the source already carried one
    page = page.replace("<body>", "<body>\n" + banner(name, commit, cut_on), 1)
    (dst / "index.html").write_text(page)
    manifest = {
        "name": name,
        "cut_on": cut_on,
        "from_commit": commit,
        "what_it_is": WHAT_IT_IS,
        "source": "app/clamp_live",
        "files": {f: sha256(dst / f) for f in FILES},
        "note": "Do not edit this folder. To correct something, cut a new frozen copy and cite that one.",
    }
    (dst / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"frozen copy {dst.relative_to(APP.parents[1])} from {commit[:12]}")
    for f, h in manifest["files"].items():
        print(f"  {h[:12]}  {f}")
    return 0


def check(name: str) -> int:
    dst = FROZEN / name
    m = json.loads((dst / MANIFEST).read_text())
    bad = [f for f, h in m["files"].items() if not (dst / f).exists() or sha256(dst / f) != h]
    if bad:
        print(f"{name}: changed since it was frozen: {', '.join(bad)}", file=sys.stderr)
        return 1
    print(f"{name}: unchanged since {m['cut_on']} (commit {m['from_commit'][:12]})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", help="name of the frozen copy, e.g. v1")
    ap.add_argument("--force", action="store_true", help="cut it again over an existing copy")
    ap.add_argument("--check", action="store_true", help="verify an existing copy against its manifest")
    a = ap.parse_args()
    return check(a.name) if a.check else cut(a.name, a.force)


if __name__ == "__main__":
    raise SystemExit(main())
