"""Fetch the CC0 meshes and materials used by the furnished scenes."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

MODELS = ("WoodenTable_03", "wooden_stool_02", "potted_plant_01")
MATERIALS = ("concrete_floor_02", "white_plaster_02")
USER_AGENT = "spatial-benchmark-assets/0.1"


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=60) as response:
        return response.read()


def files(asset: str) -> dict[str, Any]:
    return json.loads(fetch(f"https://api.polyhaven.com/files/{asset}"))


def store(path: Path, source: dict[str, Any]) -> dict[str, str]:
    data = path.read_bytes() if path.is_file() else fetch(source["url"])
    if hashlib.md5(data, usedforsecurity=False).hexdigest() != source["md5"]:
        raise ValueError(f"Poly Haven checksum mismatch for {path}.")
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return {
        "path": path.name,
        "url": source["url"],
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def model(root: Path, name: str) -> dict[str, dict[str, str]]:
    entry = files(name)["gltf"]["2k"]["gltf"]
    parts = {f"{name}_2k.gltf": entry, **entry["include"]}
    return {part: store(root / name / part, source) for part, source in parts.items()}


def material(root: Path, name: str) -> dict[str, dict[str, str]]:
    entry = files(name)
    channels = {key: entry[key]["2k"]["jpg"] for key in ("Diffuse", "Rough")}
    return {
        key: store(root / name / Path(source["url"]).name, source)
        for key, source in channels.items()
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        model_tasks = {name: pool.submit(model, root, name) for name in MODELS}
        material_tasks = {name: pool.submit(material, root, name) for name in MATERIALS}
        models = {name: task.result() for name, task in model_tasks.items()}
        materials = {name: task.result() for name, task in material_tasks.items()}
    manifest = {"source": "Poly Haven", "license": "CC0", "assets": models}
    (root / "assets.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (root / "materials.json").write_text(json.dumps(materials, indent=2) + "\n")


if __name__ == "__main__":
    main()
