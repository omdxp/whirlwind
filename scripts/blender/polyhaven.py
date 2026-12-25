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
