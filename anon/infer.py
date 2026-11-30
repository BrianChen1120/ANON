"""ANON inference: badly framed photo -> composition, subject, rationale, four expansion percentages.

    python -m anon.infer --images examples/*.jpg --out outputs/preds.jsonl --canvas-dir outputs/canvas

Settings are the ones every number in the paper was produced with: Qwen/Qwen3.5-4B (pinned
revision) + the ANON LoRA adapter, ms-swift TransformersEngine, bfloat16, greedy decoding
(temperature 0), max 400 new tokens, MAX_PIXELS 802816, batch size 1.
"""
import os

os.environ.setdefault("MAX_PIXELS", "802816")   # must be set before swift is imported

import argparse
import glob
import json
import re

from PIL import Image, ImageOps

from .canvas import SIDES, make_canvas
from .prompt import ASK, SYSTEM

BASE_MODEL = "Qwen/Qwen3.5-4B"
BASE_REVISION = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"   # the snapshot ANON was trained and evaluated on
ADAPTER = "BrianChen54923/ANON"                                     # Hugging Face model repo with the LoRA adapter
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def parse(raw):
    """model text -> dict(composition, subject, reason, expansion{top,right,bottom,left}) or None."""
    t = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S).strip()
    try:
        d = json.loads(t[t.index("{"): t.rindex("}") + 1])
        d["expansion"] = {k: max(0.0, float(d["expansion"][k])) for k in SIDES}
        return d
    except Exception:
        return None


def resolve_adapter(adapter):
    if os.path.isdir(adapter):
        return adapter
    from huggingface_hub import snapshot_download
    return snapshot_download(adapter, allow_patterns=["adapter_config.json", "adapter_model.safetensors"])


def load_image(path, exif=True):
    img = Image.open(path)
    if exif:                       # phone / camera photos: honour the EXIF orientation flag
        img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


class ANON:
    def __init__(self, adapter=ADAPTER, base=BASE_MODEL, revision=BASE_REVISION):
        from swift.infer_engine import TransformersEngine
        rev = revision if not os.path.isdir(base) else None
        self.engine = TransformersEngine(model=base, adapters=[resolve_adapter(adapter)], use_hf=True, revision=rev)

    def raw(self, images):
        """images: list of file paths or PIL images -> list of raw model strings."""
        from swift.infer_engine import InferRequest, RequestConfig
        msgs = [dict(role="system", content=SYSTEM), dict(role="user", content=ASK)]
        reqs = [InferRequest(messages=msgs, images=[im]) for im in images]
        out = self.engine.infer(reqs, RequestConfig(max_tokens=400, temperature=0), use_tqdm=len(reqs) > 1)
        return [r.choices[0].message.content for r in out]

    def __call__(self, images):
        return [parse(r) for r in self.raw(images)]


def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(f for f in glob.glob(os.path.join(p, "*")) if f.lower().endswith(IMG_EXT))
        else:
            out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--images", nargs="+", required=True, help="image files and/or folders")
    ap.add_argument("--out", default="outputs/preds.jsonl")
    ap.add_argument("--canvas-dir", default=None, help="also write <name>_canvas.png and <name>_mask.png for an outpainter")
    ap.add_argument("--adapter", default=ADAPTER, help="HF repo id or local folder with the LoRA adapter")
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--no-exif", action="store_true", help="ignore EXIF orientation (the paper's test crops carry none)")
    a = ap.parse_args()

    files = collect(a.images)
    if not files:
        raise SystemExit("no images found")
    imgs = [load_image(f, exif=not a.no_exif) for f in files]
    model = ANON(a.adapter, a.base)
    raws = model.raw(imgs)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.canvas_dir:
        os.makedirs(a.canvas_dir, exist_ok=True)
    with open(a.out, "w") as f:
        for path, img, raw in zip(files, imgs, raws):
            d = parse(raw)
            f.write(json.dumps(dict(image=path, raw=raw, pred=d), ensure_ascii=False) + "\n")
            name = os.path.basename(path)
            if d is None:
                print(f"{name}: could not parse the output\n  {raw!r}")
                continue
            e = d["expansion"]
            print(f"{name}: " + "  ".join(f"{k} +{e[k]:.0f}%" for k in SIDES) + f"\n  {d['reason']}")
            if a.canvas_dir:
                c, m = make_canvas(img, e)
                stem = os.path.splitext(name)[0]
                c.save(os.path.join(a.canvas_dir, f"{stem}_canvas.png"))
                m.save(os.path.join(a.canvas_dir, f"{stem}_mask.png"))
    print(f"{len(files)} predictions -> {a.out}")


if __name__ == "__main__":
    main()
