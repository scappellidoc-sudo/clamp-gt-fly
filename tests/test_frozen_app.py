"""Every frozen copy of the app must still be what its manifest says it is.

A frozen build exists so that a paper can cite something that does not move (app/freeze.py). The
guarantee is only worth as much as the check: this test verifies each copy under `app/frozen/`
against the SHA-256 recorded when it was cut, and fails if a file was edited, added or lost.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "app" / "frozen"
COPIES = sorted(p.name for p in FROZEN.iterdir() if (p / "MANIFEST.json").exists()) if FROZEN.exists() else []


def test_a_frozen_copy_exists():
    assert COPIES, "no frozen build yet: cut one with `python app/freeze.py <name>` before citing the app"


@pytest.mark.parametrize("name", COPIES)
def test_the_copy_is_unchanged(name):
    r = subprocess.run([sys.executable, str(ROOT / "app" / "freeze.py"), name, "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.parametrize("name", COPIES)
def test_the_copy_says_it_is_frozen_and_points_at_the_live_app(name):
    page = (FROZEN / name / "index.html").read_text()
    assert "frozen-build-banner" in page
    assert f"Frozen build {name}" in page
    assert "../../clamp_live/index.html" in page


@pytest.mark.parametrize("name", COPIES)
def test_the_manifest_records_the_commit_it_was_cut_from(name):
    m = json.loads((FROZEN / name / "MANIFEST.json").read_text())
    assert len(m["from_commit"]) == 40 and m["from_commit"] != "unknown"
    assert m["cut_on"] and m["what_it_is"]
    assert set(m["files"]) == {"index.html", "sim.js", "worker.js", "data.json"}
