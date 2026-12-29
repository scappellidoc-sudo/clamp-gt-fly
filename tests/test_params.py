"""The parameter table must not drift from the code it describes."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_params_table_matches_the_code():
    r = subprocess.run(
        [sys.executable, str(ROOT / "experiments" / "params_table.py"), "--check"],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr


def test_rendered_table_is_up_to_date():
    import importlib.util
    spec = importlib.util.spec_from_file_location("pt", ROOT / "experiments" / "params_table.py")
    pt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pt)
    assert (ROOT / "docs" / "parameters.md").read_text() == pt.render(pt.load()), \
        "run python experiments/params_table.py"
