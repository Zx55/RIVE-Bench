"""Instructions shared by the offline harnesses."""

FINAL_PROMPT = (
    "The exploration budget has ended. Give your best final answer using the "
    "images and evidence already in this conversation. Do not call tools or "
    "continue exploring. Output only the boxed selection requested in the question."
)


VISION_PROMPT = (
    "Optional offline API in your Python script: from vision_tools import vggt, sam2. "
    "vggt([1, 2]) estimates cameras, depth and points for those ordered image numbers. "
    "sam2(1, box=[x1, y1, x2, y2]) segments an image using original pixel coordinates. "
    "You can also pass points=[[x, y]] and labels=[1] for foreground (0 for background). "
    "Both return a directory under vision_outputs and file names. Use only if useful."
)
