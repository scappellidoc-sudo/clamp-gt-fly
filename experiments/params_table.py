"""Render params.yaml to docs/parameters.md and check it against the code.

    python experiments/params_table.py            # check, then write docs/parameters.md
    python experiments/params_table.py --check    # check only (used by tests/test_params.py)

A parameter entry may carry `check: {file, pattern}`. The pattern must appear literally in
that file, so a value changed in the code without being changed here fails the check, and
the published table cannot drift from the model it describes.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "params.yaml"
OUT = ROOT / "docs" / "parameters.md"

STATUS = {
    "published": "measured or fitted in a cited paper, used as published",
    "derived": "computed from published values or from our own tables, no freedom left",
    "calibrated": "fitted by us on a cited data point, so agreement with that point is not independent evidence",
    "assumed": "chosen by us, no published fit; to be swept, not trusted",
}


def load() -> dict:
    return yaml.safe_load(SPEC.read_text())


APP = "app/clamp_live/index.html"


def app_constants(text: str) -> list[str]:
    """Names of `const NAME = ...` declarations in the app whose declaration carries a number."""
    out = []
    for m in re.finditer(r"^const ([A-Za-z_$][A-Za-z0-9_$]*) = (.*)$", text, re.M):
        name, rest = m.group(1), m.group(2)
        if any(ch.isdigit() for ch in rest):
            out.append(name)
    return out


def completeness(spec: dict) -> list[str]:
    """Every numeric constant of the live app must be in the table or explicitly set aside.

    The pattern check catches a value that changes; this catches one that was never listed.
    """
    path = ROOT / APP
    if not path.is_file():
        return [f"{APP} not found"]
    text = path.read_text()
    covered = " ".join(
        p["check"]["pattern"] for g in spec["groups"] for p in g["params"]
        if p.get("check", {}).get("file") == APP
    )
    ignored = spec.get("app_constants_ignored", {})
    missing = [
        n for n in app_constants(text)
        if not re.search(rf"\b{re.escape(n)}\b", covered) and n not in ignored
    ]
    stale = [n for n in ignored if n not in app_constants(text)]
    return (
        [f"{APP}: const {n} is neither in the table nor set aside in app_constants_ignored" for n in missing]
        + [f"app_constants_ignored lists {n}, which the app no longer declares" for n in stale]
    )


def check(spec: dict) -> list[str]:
    """Return a list of problems; empty means the table matches the code."""
    problems: list[str] = []
    cache: dict[Path, str] = {}
    for group in spec["groups"]:
        for p in group["params"]:
            if p.get("status") not in STATUS:
                problems.append(f"{p['name']}: unknown status {p.get('status')!r}")
            if not p.get("source"):
                problems.append(f"{p['name']}: no source")
            c = p.get("check")
            if not c:
                continue
            path = ROOT / c["file"]
            if path not in cache:
                if not path.is_file():
                    problems.append(f"{p['name']}: {c['file']} not found")
                    cache[path] = ""
                else:
                    cache[path] = path.read_text()
            if c["pattern"] not in cache[path]:
                problems.append(f"{p['name']}: {c['pattern']!r} no longer in {c['file']}")
    return problems + completeness(spec)


def render(spec: dict) -> str:
    out = ["# Parameters of the model, with their provenance", ""]
    out += [
        "Generated from `params.yaml` by `experiments/params_table.py`; every entry that can be",
        "checked against the code is checked on each run, and `tests/test_params.py` runs that check",
        "in CI, together with a completeness check that no numeric constant of the live app is missing here.",
        "",
        "**Status of a value**",
        "",
    ]
    out += [f"- **{k}** — {v}" for k, v in STATUS.items()]
    counts: dict[str, int] = {}
    for group in spec["groups"]:
        for p in group["params"]:
            counts[p["status"]] = counts.get(p["status"], 0) + 1
    total = sum(counts.values())
    out += [
        "",
        "Of the {} parameters below: {}.".format(
            total, ", ".join(f"{counts.get(k, 0)} {k}" for k in STATUS)
        ),
        "",
    ]
    for group in spec["groups"]:
        out += [f"## {group['title']}", ""]
        if group.get("note"):
            out += [group["note"].strip(), ""]
        out += ["| Parameter | Value | Status | Swept over | Provenance | Where |", "| --- | --- | --- | --- | --- | --- |"]
        for p in group["params"]:
            unit = f" {p['unit']}" if p.get("unit") else ""
            where = f"`{p['where']}`" if p.get("where") else ""
            out.append(
                "| {} | {}{} | {} | {} | {} | {} |".format(
                    p["name"], p["value"], unit, p["status"], p.get("sweep", "—"), p["source"], where
                )
            )
        out.append("")
    return "\n".join(out)


def main() -> int:
    spec = load()
    problems = check(spec)
    for line in problems:
        print("MISMATCH:", line, file=sys.stderr)
    if problems:
        return 1
    if "--check" not in sys.argv:
        OUT.write_text(render(spec))
        print(f"wrote {OUT.relative_to(ROOT)}")
    else:
        print("params.yaml matches the code")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
