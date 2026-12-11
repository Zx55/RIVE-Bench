"""Record the identity and verified contents of a supplied asset catalogue."""

from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha


def snapshot(root: Path) -> dict[str, Any]:
    catalogues = {}
    for name in ("assets.json", "materials.json"):
        path = root / name
        if not path.is_file():
            continue
        manifest = read_json(path)
        records = manifest["assets"] if name == "assets.json" else manifest
        for asset, files in records.items():
            for key, record in files.items():
                # The model catalogue keys preserve glTF dependency directories.
                relative = key if name == "assets.json" else record["path"]
                target = root / asset / relative
                if sha(target.read_bytes()) != record["sha256"]:
                    raise ValueError(f"The asset catalogue no longer matches {target}.")
        catalogues[name] = {"sha256": sha(path.read_bytes()), "manifest": manifest}
    return {"catalogues": catalogues}
