"""Turn ANON's four percentages into an outpainting canvas + mask.

top / bottom are percentages of the input height, left / right of the input width.
The canvas keeps the input pixels and fills the new area with grey; the mask is white
where an outpainter should paint and black over the original pixels. Any outpainter that
takes (image, mask) can then fill it (the paper uses GPT Image 2.5, FLUX.1 Fill, etc.).
"""
from PIL import Image

SIDES = ("top", "right", "bottom", "left")


def expanded_size(w, h, e):
    """-> (canvas_w, canvas_h, x_offset, y_offset) for expansion dict e (percent)."""
    l, r = round(w * e["left"] / 100), round(w * e["right"] / 100)
    t, b = round(h * e["top"] / 100), round(h * e["bottom"] / 100)
    return w + l + r, h + t + b, l, t


def make_canvas(img, e, fill=(128, 128, 128)):
    """-> (canvas RGB image, mask L image) for a PIL image and expansion dict e."""
    img = img.convert("RGB")
    W, H, x, y = expanded_size(img.width, img.height, e)
    canvas = Image.new("RGB", (W, H), fill)
    canvas.paste(img, (x, y))
    mask = Image.new("L", (W, H), 255)
    mask.paste(0, (x, y, x + img.width, y + img.height))
    return canvas, mask
