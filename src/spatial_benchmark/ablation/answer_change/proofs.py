"""Recheck the byte-exact Lean sources accompanying a release receipt."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.runner import verify_axioms


def proof_files(receipt: dict[str, Any]) -> dict[str, str]:
    return {
        "SpatialProofs.lean": receipt["library_sha256"],
        **receipt["case_lean_sha256"],
        "Instance.lean": receipt["instance_sha256"],
    }


def check_verdicts(receipt: dict[str, Any], checks: dict[str, list[str]]) -> None:
    prefixes = [
        name.removesuffix("_base_gt") for name in checks if name.endswith("_base_gt")
    ]
    if len(prefixes) != 1:
        raise ValueError("Expected one checked world theorem family.")

    for variant in ("base", "twin"):
        prefix = f"{prefixes[0]}_{variant}"
        required = {f"{prefix}_gt", f"{prefix}_source"}
        required.update(option_name(prefix, letter) for letter in "ABCD")
        if (
            receipt["source_results"][variant] != "conditional"
            or not required <= checks.keys()
        ):
            raise ValueError(f"Incomplete Lean verdicts for {variant}.")


def replay(lean: Path, folder: Path, receipt: dict[str, Any]) -> None:
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    if version != receipt["lean_version"]:
        raise ValueError(f"Expected the frozen Lean version, got {version}.")

    with TemporaryDirectory() as directory:
        working = Path(directory)
        for name, digest in proof_files(receipt).items():
            data = (folder / name).read_bytes()
            if sha(data) != digest:
                raise ValueError(f"Archived Lean source changed: {name}.")
            (working / name).write_bytes(data)

        environment = os.environ | {"LEAN_PATH": directory}
        commands = [
            ["-o", f"{name}.olean", f"{name}.lean"]
            for name in ("SpatialProofs", "Spec", "Proof")
            if (working / f"{name}.lean").is_file()
        ]
        commands.append(["Instance.lean"])
        logs = []
        for command in commands:
            process = subprocess.run(
                [lean, "--trust=0", *command],
                cwd=working,
                env=environment,
                capture_output=True,
                text=True,
                timeout=240,
                check=False,
            )
            logs.append(process.stdout + process.stderr)
            if process.returncode:
                raise ValueError(f"Lean rejected {receipt['case_id']}: {logs[-1]}")

    checks = verify_axioms(logs[-1])
    if checks != receipt["axioms"]:
        raise ValueError("Replayed declarations differ from the frozen receipt.")
    check_verdicts(receipt, checks)
    (folder / "lean.log").write_text("\n".join(logs))
