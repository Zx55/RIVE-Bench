"""Snapshot proof modules, call the Lean kernel, and audit transitive axioms."""

import os
import subprocess
from pathlib import Path
from shutil import copy2
from typing import Any

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.paths import BENCHMARK_ROOT

LEAN_VERSION = "4.19.0"
ALLOWED_AXIOMS = {"propext", "Quot.sound", "Classical.choice"}


def verify_axioms(output: str) -> dict[str, list[str]]:
    checks = {}
    for line in output.splitlines():
        if " does not depend on any axioms" in line:
            checks[line.split("'")[1]] = []
        elif " depends on axioms: [" in line:
            name = line.split("'")[1]
            raw = line.split(" depends on axioms: [", 1)[1].removesuffix("]")
            axioms = raw.split(", ")
            unexpected = set(axioms) - ALLOWED_AXIOMS
            if unexpected:
                raise ValueError(f"{name} uses unchecked axioms: {sorted(unexpected)}")
            checks[name] = axioms
    if not checks:
        raise ValueError("No Lean theorem axiom checks were emitted.")
    return checks


def run_lean(lean: Path, output: Path, case_sources: Path | None) -> dict[str, Any]:
    lean = lean.resolve(strict=True)
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    if not version.startswith(f"Lean (version {LEAN_VERSION},"):
        raise ValueError(f"Expected Lean {LEAN_VERSION}, got {version}")
    common = BENCHMARK_ROOT / "lean" / "SpatialProofs.lean"
    copy2(common, output / common.name)
    modules = [common.stem]
    case_hashes = {}
    if case_sources is not None:
        for module in ("Spec", "Proof"):
            name = f"{module}.lean"
            snapshot = output / name
            copy2(case_sources / name, snapshot)
            case_hashes[name] = sha(snapshot.read_bytes())
            modules.append(module)

    environment = os.environ | {"LEAN_PATH": str(output)}
    commands = [["-o", f"{module}.olean", f"{module}.lean"] for module in modules]
    commands.append(["Instance.lean"])
    log = []
    for args in commands:
        process = subprocess.run(
            [lean, "--trust=0", *args],
            cwd=output,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )
        log.append(process.stdout + process.stderr)
        if process.returncode != 0:
            (output / "lean.log").write_text("\n".join(log))
            raise ValueError(f"Lean rejected the instance. See {output / 'lean.log'}")
    (output / "lean.log").write_text("\n".join(log))
    return {
        "lean_version": version,
        "axioms": verify_axioms(log[-1]),
        "case_lean_sha256": case_hashes,
    }
