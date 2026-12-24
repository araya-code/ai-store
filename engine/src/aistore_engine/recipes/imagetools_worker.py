"""Image tools worker. Runs inside the isolated 'speech' uv environment (onnxruntime, numpy, pillow).

  python imagetools_worker.py remove-bg --model DIR --input IMG --out OUT.png
  python imagetools_worker.py depth --model DIR --input IMG --out OUT.png [--colorize]
  python imagetools_worker.py upscale --model DIR --input IMG --out OUT.png

Progress lines: "PROGRESS <0..1> <message>". Last line: "RESULT <json>".
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def progress(p: float, msg: str) -> None:
    print(f"PROGRESS {p:.3f} {msg}", flush=True)


def result(obj: dict) -> None:
    print("RESULT " + json.dumps(obj, ensure_ascii=False), flush=True)


def find_onnx(model_dir: str) -> Path:
    files = sorted(Path(model_dir).rglob("*.onnx"))
    if not files:
        raise SystemExit(f"No .onnx file found in {model_dir}")
    return files[0]


def with_session(path: Path, work):
    """Open an ONNX model and run work(session, device) on the GPU through DirectML when it
    works, else on the CPU. Returns what work returns.
    """
    import onnxruntime as ort

    def attempt(providers: list[str]):
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        # BiRefNet at 1024x1024 is memory hungry; without the arena it peaks a few GB lower.
        opts.enable_cpu_mem_arena = False
        opts.enable_mem_pattern = False
        if "DmlExecutionProvider" in providers:  # required by DirectML
            opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        sess = ort.InferenceSession(str(path), opts, providers=providers)
        return work(sess, "GPU" if sess.get_providers()[0].startswith("Dml") else "CPU")

    cpu = ["CPUExecutionProvider"]
    if "DmlExecutionProvider" in ort.get_available_providers():
        try:
            return attempt(["DmlExecutionProvider", *cpu])
        except Exception as e:  # noqa: BLE001 - some GPUs/drivers can't run every operator
            print(f"GPU run failed, using the CPU instead: {e}", flush=True)
    return attempt(cpu)


def run_once(sess, x):
    """Feed one array to a session, matching its float precision. Returns the last output."""
    import numpy as np

    inp = sess.get_inputs()[0]
    if inp.type == "tensor(float16)":
        x = x.astype(np.float16)
    return sess.run(None, {inp.name: x})[-1]


def infer_onnx(path: Path, make_input, message: str):
    """Run an ONNX model once. make_input(model_input) builds the input array."""

    def work(sess, device):
        x = make_input(sess.get_inputs()[0])
        progress(0.3, f"{message} ({device})")
        return run_once(sess, x)

    return with_session(path, work)


def to_tensor(rgb, width: int, height: int, resample):
    """PIL RGB image -> 1x3xHxW float32, resized and ImageNet-normalized."""
    import numpy as np

    x = np.asarray(rgb.resize((width, height), resample), dtype=np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    return x.transpose(2, 0, 1)[None]


def run_model(path: Path, rgb) -> "object":
    """Run the segmentation model on a PIL RGB image. Returns a float32 HxW mask in 0..1."""
    import numpy as np
    from PIL import Image

    def make_input(inp):
        shape = inp.shape
        h = shape[2] if len(shape) == 4 and isinstance(shape[2], int) else 1024
        w = shape[3] if len(shape) == 4 and isinstance(shape[3], int) else 1024
        return to_tensor(rgb, w, h, Image.BILINEAR)

    out = infer_onnx(path, make_input, "Finding the subject")  # BiRefNet's last output is the finest mask
    mask = np.asarray(out, dtype=np.float32)
    mask = mask.reshape(mask.shape[-2], mask.shape[-1])
    if mask.min() < 0.0 or mask.max() > 1.0:  # logits
        mask = 1.0 / (1.0 + np.exp(-np.clip(mask, -50, 50)))
    return mask


def depth_size(width: int, height: int) -> tuple[int, int]:
    """Model input size: short side about 518 px, aspect kept, both sides multiples of 14.

    The long side is capped so that panoramas don't run out of memory.
    """
    scale = min(518 / min(width, height), 1554 / max(width, height))
    return tuple(max(14, round(side * scale / 14) * 14) for side in (width, height))


def turbo(gray) -> "object":
    """HxW floats in 0..1 -> HxWx3 uint8 with the Turbo colormap (polynomial approximation)."""
    import numpy as np

    coef = np.array([  # one row per channel: coefficients of x^0 .. x^5
        [0.13572138, 4.61539260, -42.66032258, 132.13108234, -152.94239396, 59.28637943],
        [0.09140261, 2.19418839, 4.84296658, -14.18503333, 4.27729857, 2.82956604],
        [0.10667330, 12.64194608, -60.58204836, 110.36276771, -89.90310912, 27.34824973],
    ], dtype=np.float32)
    rgb = np.empty((*gray.shape, 3), dtype=np.uint8)
    for c in range(3):
        v = np.full(gray.shape, coef[c, 5], dtype=np.float32)
        for k in range(4, -1, -1):
            v = v * gray + coef[c, k]
        rgb[..., c] = np.clip(v * 255.0 + 0.5, 0, 255)
    return rgb


def depth(a) -> dict:
    import numpy as np
    from PIL import Image, ImageOps

    progress(0.05, "Reading image")
    with Image.open(a.input) as src:
        img = ImageOps.exif_transpose(src).convert("RGB")
    progress(0.1, "Loading model")
    w, h = depth_size(*img.size)
    out = infer_onnx(find_onnx(a.model), lambda _: to_tensor(img, w, h, Image.BICUBIC), "Estimating depth")
    raw = np.asarray(out, dtype=np.float32)
    raw = raw.reshape(raw.shape[-2], raw.shape[-1])

    progress(0.9, "Saving depth map")
    d = np.asarray(Image.fromarray(raw).resize(img.size, Image.BILINEAR), dtype=np.float32)
    lo, hi = float(d.min()), float(d.max())
    d = (d - lo) / (hi - lo) if hi > lo else np.zeros_like(d)  # 1 = nearest

    gray_path = Path(a.out)
    gray_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((d * 65535.0 + 0.5).astype(np.uint16)).save(gray_path, "PNG")
    image = gray_path
    if a.colorize:
        image = gray_path.with_name(f"{gray_path.stem}-color.png")
        Image.fromarray(turbo(d)).save(image, "PNG")
    return {"image": str(image), "depth16": str(gray_path), "width": img.width, "height": img.height}


def remove_bg(a) -> dict:
    import numpy as np
    from PIL import Image, ImageChops, ImageOps

    progress(0.05, "Reading image")
    with Image.open(a.input) as src:
        img = ImageOps.exif_transpose(src).convert("RGBA")
    progress(0.1, "Loading model")
    mask = run_model(find_onnx(a.model), img.convert("RGB"))
    progress(0.9, "Saving transparent PNG")
    alpha = Image.fromarray((mask * 255.0 + 0.5).astype(np.uint8)).resize(img.size, Image.BILINEAR)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), alpha))  # keep transparency the input already had
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    return {"image": str(out), "width": img.width, "height": img.height}


UPSCALE = 4
MAX_SIDE = 1600  # longest input side; a bigger picture would give an output over 6400 px
TILE = 256  # model input per tile
OVERLAP = 16  # context around each tile that is thrown away, so tile borders don't show


def upscale(a) -> dict:
    import numpy as np
    from PIL import Image, ImageOps

    progress(0.02, "Reading image")
    with Image.open(a.input) as src:
        img = ImageOps.exif_transpose(src)
        has_alpha = "A" in img.getbands() or "transparency" in img.info
        img = img.convert("RGBA" if has_alpha else "RGB")
    original = img.size
    if max(original) > MAX_SIDE:
        ratio = MAX_SIDE / max(original)
        img = img.resize(tuple(max(1, round(side * ratio)) for side in original), Image.LANCZOS)
    width, height = img.size
    pixels = np.asarray(img.convert("RGB"))

    step = TILE - 2 * OVERLAP  # the part of each tile that is kept
    corners = [(x, y) for y in range(0, height, step) for x in range(0, width, step)]

    def work(sess, device):
        out = np.empty((height * UPSCALE, width * UPSCALE, 3), dtype=np.uint8)
        for i, (x, y) in enumerate(corners):
            progress(0.05 + 0.85 * i / len(corners), f"Upscaling tile {i + 1} of {len(corners)} ({device})")
            x0, y0 = max(0, x - OVERLAP), max(0, y - OVERLAP)
            tile = pixels[y0:min(height, y + step + OVERLAP), x0:min(width, x + step + OVERLAP)]
            big = run_once(sess, tile.transpose(2, 0, 1)[None].astype(np.float32) / 255.0)
            big = np.asarray(big[0], dtype=np.float32).transpose(1, 2, 0)
            top, left = (y - y0) * UPSCALE, (x - x0) * UPSCALE
            h, w = min(step, height - y) * UPSCALE, min(step, width - x) * UPSCALE
            out[y * UPSCALE:y * UPSCALE + h, x * UPSCALE:x * UPSCALE + w] = (
                np.clip(big[top:top + h, left:left + w], 0.0, 1.0) * 255.0 + 0.5)
        return out

    progress(0.03, "Loading model")
    big = Image.fromarray(with_session(find_onnx(a.model), work))
    progress(0.92, "Saving image")
    if has_alpha:
        big.putalpha(img.getchannel("A").resize(big.size, Image.BICUBIC))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    big.save(out, "PNG", compress_level=4)
    res = {"image": str(out), "width": big.width, "height": big.height, "scale": UPSCALE}
    if img.size != original:
        res["downscaled_from"] = list(original)
        res["note"] = (f"The picture was {original[0]}x{original[1]}, so it was shrunk to {width}x{height} "
                       f"before upscaling (the limit is {MAX_SIDE} px on the long side).")
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("remove-bg", "depth", "upscale"):
        p = sub.add_parser(name)
        p.add_argument("--model", required=True)
        p.add_argument("--input", required=True)
        p.add_argument("--out", required=True)
        if name == "depth":
            p.add_argument("--colorize", action="store_true")
    a = ap.parse_args()
    result({"remove-bg": remove_bg, "depth": depth, "upscale": upscale}[a.cmd](a))


if __name__ == "__main__":
    main()
