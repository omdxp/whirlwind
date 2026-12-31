# Downloads Poly Haven's CC0 photoscanned models as glTF, each with its
# buffer and textures at the resolution asked for, into a folder of its
# own under the cache. Run as a script with the folder and the models'
# names, or import `fetch` from another script.
import json
import os
import sys
import urllib.request

API = "https://api.polyhaven.com"
AGENT = {"User-Agent": "whirlwind-assets"}


def _get(url):
    req = urllib.request.Request(url, headers=AGENT)
    return urllib.request.urlopen(req, timeout=120).read()


def fetch(name, out_dir, res="1k"):
    """The path of model `name`'s glTF under `out_dir`, downloaded with
    everything it reads the first time it's asked for."""
    folder = os.path.join(out_dir, name)
    files = json.loads(_get("%s/files/%s" % (API, name)))
    entry = files["gltf"].get(res) or files["gltf"][sorted(files["gltf"])[0]]
    gltf = entry["gltf"]
    path = os.path.join(folder, os.path.basename(gltf["url"]))
    if os.path.exists(path):
        return path
    os.makedirs(folder, exist_ok=True)
    for rel, inc in gltf.get("include", {}).items():
        dest = os.path.join(folder, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not os.path.exists(dest):
            open(dest, "wb").write(_get(inc["url"]))
    open(path, "wb").write(_get(gltf["url"]))
    return path


# Where the coffee cart's things have writing on them, in its texture's
# pixels at 1k: left, top, right, bottom.
CART_PRINT = [
    (354, 112, 382, 225), (304, 263, 324, 341), (583, 42, 643, 349), (718, 27, 819, 333), (620, 414, 674, 495),
    (737, 434, 825, 697), (882, 545, 997, 690), (586, 582, 653, 677), (414, 620, 505, 721), (377, 620, 414, 724),
    (448, 847, 535, 955), (859, 934, 906, 976), (542, 781, 562, 811)]


def unprinted_cart(out_dir):
    """The path of the coffee cart's glTF with no names or labels on what
    it carries, only their colours. Runs in Blender."""
    import bpy
    import numpy as np
    src = fetch("CoffeeCart_01", out_dir)
    path = os.path.join(os.path.dirname(src), "coffee_cart_plain.gltf")
    if os.path.exists(path):
        return path
    doc = json.load(open(src))
    entry = next(i for i in doc["images"] if i["name"] == "CoffeeCart_01_props_diff")
    image = bpy.data.images.load(os.path.join(os.path.dirname(src), entry["uri"]))
    wide, high = image.size
    pixels = np.array(image.pixels[:], np.float32).reshape(high, wide, 4)[::-1]
    for box in CART_PRINT:
        x0, y0, x1, y1 = (v * wide // 1024 for v in box)
        part = pixels[y0:y1, x0:x1]
        # Three patches each way, one running into the next.
        cells = np.array([[c.mean((0, 1)) for c in np.array_split(r, 3, 1)] for r in np.array_split(part, 3, 0)])
        for axis, long in ((0, y1 - y0), (1, x1 - x0)):
            at = np.clip((np.arange(long) + 0.5) * 3 / long - 0.5, 0, 2)
            low = np.minimum(at.astype(int), 1)
            t = (at - low).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
            cells = cells.take(low, axis) * (1 - t) + cells.take(low + 1, axis) * t
        pixels[y0:y1, x0:x1] = cells
    image.pixels = pixels[::-1].ravel()
    entry["uri"] = "textures/coffee_cart_plain_diff_1k.jpg"
    image.filepath_raw = os.path.join(os.path.dirname(src), entry["uri"])
    image.file_format = "JPEG"
    image.save()
    json.dump(doc, open(path, "w"))
    return path


if __name__ == "__main__":
    out = sys.argv[1]
    res = "1k"
    for n in sys.argv[2:]:
        if n.startswith("res="):
            res = n[4:]
            continue
        p = fetch(n, out, res)
        size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(os.path.dirname(p)) for f in fs)
        print("%-36s %6.1f MB" % (n, size / 1e6))
