"""Run a pinned vision model on explicitly supplied case images."""

import argparse
import json
import sys
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


@cache
def load_vggt(source: str, weights: str, device: str) -> Any:
    from safetensors.torch import load_model

    sys.path.insert(0, source)
    from vggt.models.vggt import VGGT

    model = VGGT()
    load_model(model, weights)
    return model.eval().to(device)


def vggt(
    payload: dict[str, Any], assets: dict[str, str], output: Path
) -> dict[str, Any]:
    import torch

    device = assets["device"]
    model = load_vggt(assets["vggt_source"], assets["vggt_weights"], device)
    from vggt.utils.load_fn import load_and_preprocess_images_square
    from vggt.utils.pose_enc import pose_encoding_to_extri_intri

    images, regions = load_and_preprocess_images_square(
        payload["paths"], target_size=518
    )
    with torch.inference_mode():
        prediction = model(images.to(device))
        extrinsics, intrinsics = pose_encoding_to_extri_intri(
            prediction["pose_enc"], images.shape[-2:]
        )

    arrays = {
        key: prediction[key][0].float().cpu().numpy()
        for key in ("depth", "depth_conf", "world_points", "world_points_conf")
    }
    np.savez_compressed(
        output / "geometry.npz",
        **arrays,
        world_to_camera=extrinsics[0].float().cpu().numpy(),
        intrinsics=intrinsics[0].float().cpu().numpy(),
        original_regions=regions.numpy(),
    )
    return {
        "file": "geometry.npz",
        "image_numbers": payload["images"],
        "grid_size": [518, 518],
        "region_fields": ["x1", "y1", "x2", "y2", "original_width", "original_height"],
        "scale": "model-relative",
    }


@cache
def load_sam2(source: str, weights: str, device: str) -> Any:
    sys.path.insert(0, source)
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor

    return SAM2ImagePredictor(
        build_sam2(
            "configs/sam2.1/sam2.1_hiera_s.yaml",
            weights,
            device=device,
            apply_postprocessing=False,
        )
    )


def sam2(
    payload: dict[str, Any], assets: dict[str, str], output: Path
) -> dict[str, Any]:
    import torch

    predictor = load_sam2(
        assets["sam2_source"], assets["sam2_weights"], assets["device"]
    )
    with Image.open(payload["paths"][0]) as original:
        image = np.asarray(original.convert("RGB"))
    try:
        with torch.inference_mode():
            predictor.set_image(image)
            masks, scores, _ = predictor.predict(
                point_coords=np.asarray(payload["points"])
                if payload.get("points")
                else None,
                point_labels=np.asarray(payload["labels"])
                if payload.get("labels")
                else None,
                box=np.asarray(payload["box"]) if payload.get("box") else None,
                multimask_output=True,
            )
    finally:
        predictor.reset_predictor()
    names = []
    for index, mask in enumerate(masks, start=1):
        name = f"mask-{index}.png"
        Image.fromarray(mask.astype(np.uint8) * 255).save(output / name)
        names.append(name)
    return {"image_number": payload["image"], "masks": names, "scores": scores.tolist()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.request.read_text())
    payload = data["payload"]
    result = {"vggt": vggt, "sam2": sam2}[payload["tool"]](
        payload, data["assets"], args.output
    )
    (args.output / "result.json").write_text(json.dumps(result) + "\n")


if __name__ == "__main__":
    main()
