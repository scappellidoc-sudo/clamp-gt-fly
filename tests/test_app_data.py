"""The live app's data.json must not drift from the connectome it claims to come from.

data.json is the only published file of this repository that is derived from the FlyWire data and
cannot be rebuilt from what the repository contains: the two build scripts read
`data/Connectivity_783.parquet` and the FlyWire annotation table, which are not ours to redistribute
(Shiu et al. 2024, CC BY-NC; see DATA_LICENSE.md). So the checks come in two levels.

Always, everywhere, including CI: the published file matches the SHA-256 recorded in
`app/clamp_live/data.sha256`, and its contents hold together (the counts in `meta` are the real
counts, every edge points at a neuron that exists, the modulatory groups have the sizes the notebook
states, and the Gr43a group is exactly the role's four cells).

Where the connectome is present, the Gr43a part of the file is rebuilt from it on a copy and
compared byte for byte, which is the part of the pipeline that needs no annotation table. The
IPC and CB4202 part needs that table: point FLYWIRE_ANNOTATIONS at it and the whole file is rebuilt.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from flystate import data, neurons

APP = Path(__file__).resolve().parents[1] / "app" / "clamp_live"
DATA = APP / "data.json"
SUMS = APP / "data.sha256"
PARQUET = data.DATA_DIR / "Connectivity_783.parquet"
ANN = os.environ.get("FLYWIRE_ANNOTATIONS", "")

needs_connectome = pytest.mark.skipif(
    not PARQUET.exists(), reason=f"{PARQUET} is absent: the FlyWire connectivity file is not redistributed here"
)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def published():
    return json.loads(DATA.read_text())


def test_checksum_matches_the_recorded_one():
    want, name = SUMS.read_text().split()
    assert name == "data.json"
    assert sha256(DATA) == want, (
        "app/clamp_live/data.json has changed without data.sha256 being updated. If the change is "
        "intended, rebuild the file with the two build scripts and record the new checksum."
    )


def test_meta_counts_are_the_real_counts(published):
    assert published["meta"]["n"] == len(published["neurons"])
    assert published["meta"]["e"] == len(published["edges"]["w"])
    e = published["edges"]
    assert len(e["pre"]) == len(e["post"]) == len(e["w"])


def test_every_edge_points_at_a_neuron_that_exists(published):
    n = len(published["neurons"])
    e = published["edges"]
    assert min(e["pre"]) >= 0 and min(e["post"]) >= 0
    assert max(e["pre"]) < n and max(e["post"]) < n
    assert all(w != 0 for w in e["w"]), "an edge of weight zero would be drawn but do nothing"


def test_the_modulatory_groups_are_the_ones_the_notebook_states(published):
    mod = [u for u in published["neurons"] if u.get("mod")]
    sizes = {k: sum(1 for u in mod if u["mod"] == k) for k in {u["mod"] for u in mod}}
    assert sizes == {"IPC": 18, "DA": 1, "GR": 4}
    assert len(published["neurons"]) - len(mod) == 620, "the faithful sub-circuit is 620 neurons (M3)"


def test_the_gr43a_group_is_the_role(published):
    shown = {int(u["id"]) for u in published["neurons"] if u.get("mod") == "GR"}
    assert shown == {int(r) for r in neurons.ids("Gr43a_brain_candidate")}


def test_the_ipc_do_not_drive_the_circuit(published):
    """Notebook I1: the IPC synapses onto the rest are left out, so insulin acts only humorally."""
    ipc = {i for i, u in enumerate(published["neurons"]) if u.get("mod") == "IPC"}
    e = published["edges"]
    out = [(a, b) for a, b in zip(e["pre"], e["post"]) if a in ipc and b not in ipc]
    assert out == [], f"{len(out)} IPC output edges onto the circuit; they should be left out"


def rebuild(tmp_path, *scripts):
    """Run build scripts on a copy of the published file and return the copy."""
    copy = tmp_path / "data.json"
    shutil.copy(DATA, copy)
    env = {**os.environ, "CLAMP_DATA_JSON": str(copy)}
    for script, *args in scripts:
        r = subprocess.run([sys.executable, str(APP / script), *args], env=env, capture_output=True, text=True)
        assert r.returncode == 0, f"{script} failed:\n{r.stdout}\n{r.stderr}"
    return copy


@needs_connectome
def test_the_gr43a_cells_come_from_the_connectome(tmp_path):
    """build_gr43a.py strips the group and adds it again from the connectome: the file must not move."""
    assert sha256(rebuild(tmp_path, ("build_gr43a.py",))) == sha256(DATA)


@needs_connectome
@pytest.mark.skipif(
    not (ANN and Path(ANN).exists()),
    reason="set FLYWIRE_ANNOTATIONS to the FlyWire neuron annotation table to rebuild the whole file",
)
def test_the_whole_file_comes_from_the_connectome(tmp_path):
    """The full pipeline: build_mod.py rebuilds the 620-neuron base plus IPC and CB4202, then
    build_gr43a.py adds the fructose candidates back."""
    assert sha256(rebuild(tmp_path, ("build_mod.py", ANN), ("build_gr43a.py",))) == sha256(DATA)
