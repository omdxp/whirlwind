# The mountains round the valley, as they stand: the heights and the
# photographs from the air of the Reuss valley down to Lake Uri, surveyed
# by the Federal Office of Topography swisstopo and free to use with its
# name given. Each square kilometre is fetched once into a cache, two
# metres a pixel; `heights` and `colours` read them anywhere.
import concurrent.futures
import json
import math
import os
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "..", "fun-out", "swisstopo")
SEARCH = "https://data.geo.admin.ch/api/stac/v0.9/collections/%s/items?bbox=%s&limit=100"
# Where the engine's (0, 0) lies in Switzerland's grid, metres east and
# north; which way its south, down the valley to the lake, runs there,
# degrees west of north; how many of its metres a real one is, and a real
# one's height. The valley is drawn in, its floor being wider than the town
# wants, and its walls stand a little steeper for it.
ORIGIN = (2691400.0, 1190300.0)
TURN = math.radians(19.0)
DRAWN = 0.6
RAISED = 0.75
# What of the engine's ground is read from it, west to east and south to
# north, and the grid its heights are kept on.
REACH = (-3600.0, 3600.0, -11400.0, 4800.0)
STEP = 1.5
AROUND = "8.42,46.74,8.80,47.10"
# Pixels along a square's side.
SIDE = 500
KINDS = {"heights": "ch.swisstopo.swissalti3d", "colours": "ch.swisstopo.swissimage-dop10"}


def surveyed(x, y):
    """Where the engine's (x, y), arrays or numbers, lies in the survey,
    metres east and north."""
    down = (-math.sin(TURN), math.cos(TURN))
    east = (x * -down[1] + y * -down[0]) / DRAWN
    north = (x * down[0] + y * -down[1]) / DRAWN
    return ORIGIN[0] + east, ORIGIN[1] + north


def squares():
    """The corners, in kilometres, of the squares the ground is read from."""
    x, y = np.meshgrid(np.arange(REACH[0], REACH[1] + 1, 100.0), np.arange(REACH[2], REACH[3] + 1, 100.0))
    e, n = surveyed(x, y)
    return set(zip((e // 1000).astype(int).ravel().tolist(), (n // 1000).astype(int).ravel().tolist()))


def read(url):
    req = urllib.request.Request(url, headers={"User-Agent": "whirlwind-assets"})
    return urllib.request.urlopen(req, timeout=60).read()


def newest(kind):
    """The address of each square's newest two metre picture, by its corner."""
    listed = os.path.join(CACHE, kind + ".json")
    if os.path.exists(listed):
        return {tuple(map(int, k.split("-"))): v for k, v in json.load(open(listed)).items()}
    found = {}
    page = SEARCH % (KINDS[kind], AROUND)
    while page:
        got = json.loads(read(page))
        for item in got["features"]:
            _, year, corner = item["id"].rsplit("_", 2)
            for asset in item["assets"].values():
                href = asset["href"]
                if "_2_2056" in href and href.endswith(".tif") and year > found.get(corner, ("", ""))[0]:
                    found[corner] = (year, href)
        page = next((l["href"] for l in got.get("links", ()) if l["rel"] == "next"), None)
    os.makedirs(CACHE, exist_ok=True)
    json.dump({k: v[1] for k, v in found.items()}, open(listed, "w"))
    return newest(kind)


def fetch(kind):
    """Every square of `kind` there is, by its corner: the path of its file."""
    folder = os.path.join(CACHE, kind)
    os.makedirs(folder, exist_ok=True)
    jobs = {}
    wanted = squares()
    for (e, n), url in newest(kind).items():
        if (e, n) in wanted:
            jobs[(e, n)] = (url, os.path.join(folder, "%d-%d.tif" % (e, n)))

    def get(job):
        url, path = job
        if not os.path.exists(path):
            data = read(url)
            open(path + ".part", "wb").write(data)
            os.replace(path + ".part", path)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(get, jobs.values()))
    return {k: path for k, (_, path) in jobs.items()}


def pieced(kind, channels, dtype):
    """Every square of `kind` side by side, its rows from the north, with
    the survey's kilometres at its west and north edges."""
    import OpenImageIO as oiio
    paths = fetch(kind)
    west, east = min(e for e, _ in paths), max(e for e, _ in paths) + 1
    south, north = min(n for _, n in paths), max(n for _, n in paths) + 1
    out = np.zeros(((north - south) * SIDE, (east - west) * SIDE, channels), dtype)
    for (e, n), path in paths.items():
        px = oiio.ImageBuf(path).get_pixels(oiio.FLOAT if dtype == np.float32 else oiio.UINT8)[..., :channels]
        i, j = (north - 1 - n) * SIDE, (e - west) * SIDE
        out[i:i + SIDE, j:j + SIDE] = px[:SIDE, :SIDE]
    return out, west * 1000.0, north * 1000.0


def laid(kind, step, channels, dtype):
    """`kind` read over all of `REACH`, a value every `step` metres, its
    rows from the south."""
    whole, west, north = pieced(kind, channels, dtype)
    metres = 1000.0 / SIDE
    xs = np.arange(REACH[0], REACH[1] + step / 2, step, np.float64)
    ys = np.arange(REACH[2], REACH[3] + step / 2, step, np.float64)
    out = np.empty((len(ys), len(xs), channels), dtype)
    for r, y in enumerate(ys):
        e, n = surveyed(xs, y)
        j = np.clip((e - west) / metres - 0.5, 0, whole.shape[1] - 1.001)
        i = np.clip((north - n) / metres - 0.5, 0, whole.shape[0] - 1.001)
        i0, j0 = i.astype(int), j.astype(int)
        fi, fj = (i - i0)[:, None], (j - j0)[:, None]
        row = ((whole[i0, j0] * (1 - fj) + whole[i0, j0 + 1] * fj) * (1 - fi) +
               (whole[i0 + 1, j0] * (1 - fj) + whole[i0 + 1, j0 + 1] * fj) * fi)
        out[r] = row if dtype == np.float32 else np.clip(row + 0.5, 0, 255)
    return out[..., 0] if channels == 1 else out


def blurred(grid, cells):
    """`grid` averaged over `cells` either side, twice over, softly."""
    out = grid.astype(np.float64)
    for _ in range(2):
        for axis in (0, 1):
            wide = np.concatenate([np.repeat(np.take(out, [0], axis), cells + 1, axis), out,
                                   np.repeat(np.take(out, [-1], axis), cells, axis)], axis)
            run = np.cumsum(wide, axis)
            n = out.shape[axis]
            out = (np.take(run, range(2 * cells + 1, 2 * cells + 1 + n), axis) - np.take(run, range(0, n), axis)) / (2 * cells + 1)
    return out.astype(np.float32)


def eased(lo, hi, v):
    t = np.clip((v - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# The lake's height in the survey, metres over the sea; how high over it
# the plain it's come from lies at its shore, here; and the height all water
# stands at here, as terrain.py has it.
LAKE = 433.7
SHORE = 1.6
# How far over the lowest of it the floor's laid.
FLOOR = 2.4
WATER = -4.2
# How deep the lake's drawn, and how steeply it gets there.
LAKE_DEEP = 16.0
_kept = {}


def ground():
    """The land's heights over `REACH`, a row every `STEP` metres from the
    south: the valley's floor drawn level from end to end, so the river runs
    down it at one height, its dams and the motorway's banks smoothed out,
    and the lake given a bed."""
    if "ground" in _kept:
        return _kept["ground"]
    path = os.path.join(CACHE, "ground.npy")
    if os.path.exists(path) and os.path.getmtime(path) > os.path.getmtime(__file__):
        _kept["ground"] = np.load(path)
        return _kept["ground"]
    h = laid("heights", STEP, 1, np.float32)
    lake = h < LAKE + 0.5
    ys = np.arange(h.shape[0]) * STEP + REACH[2]
    # The floor's own height along the valley.
    middle = slice(int((-500 - REACH[0]) / STEP), int((700 - REACH[0]) / STEP))
    floor = np.array(
        [np.percentile(row[~wet], 10) if (~wet).sum() > 40 else LAKE for row, wet in zip(h[:, middle], lake[:, middle])])
    floor[ys < -2500] = LAKE + SHORE
    floor = np.maximum.accumulate(floor)
    floor = blurred(np.repeat(floor[:, None], 3, 1), int(150 / STEP))[:, 1]
    h = (h - floor[:, None]) * RAISED
    # Level where the floor is, keeping only its broad lie.
    broad = blurred(np.minimum(h, 12.0), int(66 / STEP))
    h += (broad - h) * (1 - eased(5.0, 16.0, broad)) * (1 - eased(7.0, 20.0, h))
    # And nowhere low enough for the river to find.
    h += FLOOR * eased(-2650, -2300, ys)[:, None]
    h = np.where(h < 0.0, 0.25 * h, h)
    shore = blurred(lake.astype(np.float32), int(24 / STEP))
    h = np.where(lake, WATER - 0.4 - LAKE_DEEP * eased(0.5, 1.0, shore) - 25.0 * eased(0.9, 1.0, blurred(lake.astype(np.float32), int(120 / STEP))),
                 np.maximum(h, WATER + 0.5))
    h = h.astype(np.float32)
    np.save(path, h)
    _kept["ground"] = h
    return h


def heights(x, y):
    """The land's height at (x, y), arrays or numbers."""
    h = ground()
    j = np.clip((np.asarray(x, np.float64) - REACH[0]) / STEP, 0, h.shape[1] - 1.001)
    i = np.clip((np.asarray(y, np.float64) - REACH[2]) / STEP, 0, h.shape[0] - 1.001)
    i0, j0 = i.astype(int), j.astype(int)
    fi, fj = i - i0, j - j0
    return ((h[i0, j0] * (1 - fj) + h[i0, j0 + 1] * fj) * (1 - fi) + (h[i0 + 1, j0] * (1 - fj) + h[i0 + 1, j0 + 1] * fj) * fi)


def height(x, y):
    """The land's height at one place, quickly."""
    h = ground()
    j = min(max((x - REACH[0]) / STEP, 0.0), h.shape[1] - 1.001)
    i = min(max((y - REACH[2]) / STEP, 0.0), h.shape[0] - 1.001)
    a, b = int(i), int(j)
    f, g = i - a, j - b
    return float((h[a, b] * (1 - g) + h[a, b + 1] * g) * (1 - f) + (h[a + 1, b] * (1 - g) + h[a + 1, b + 1] * g) * f)


# Metres a pixel of the ground's picture.
SHOT = 1.2
TOLD = 2.4


def picture():
    """The ground seen from straight above over `REACH`, linear colour, a
    pixel every `SHOT` metres from the south: the survey's photographs, the
    shadows the sun threw in them filled in, and roads, yards and roofs on
    the valley's floor grown over from the fields round them, as is the river
    they show."""
    path = os.path.join(CACHE, "picture.npy")
    if os.path.exists(path) and os.path.getmtime(path) > os.path.getmtime(__file__):
        return np.load(path)
    c = laid("colours", SHOT, 3, np.uint8).astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)
    ys, xs = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(np.float32) * SHOT
    h = heights(xs + REACH[0], ys + REACH[2]).astype(np.float32)
    # On the floor, what's grey, or bluer than any plant, was built, or is
    # the river the survey has.
    green = c[..., 1] - np.maximum(c[..., 0], c[..., 2])
    dy, dx = np.gradient(blurred(h, 4), SHOT)
    level = (np.hypot(dx, dy) < 0.32) & (h < 95.0)
    del dy, dx
    made = (green < 0.1 * c[..., 1]) & ((h < 14.0) | level) & (h > WATER + 0.6)
    made = blurred(made.astype(np.float32), 3) > 0.1
    kept = (~made).astype(np.float32) * (h > WATER + 0.6)
    weight = blurred(kept, 30) + 1e-4
    broad = np.dstack([blurred(c[..., k] * kept, 30) / weight for k in range(3)])
    # Given the grain of a field from beside it.
    grain = c / (np.dstack([blurred(c[..., k], 6) for k in range(3)]) + 1e-3)
    grain = np.where(made[..., None], np.clip(np.roll(grain, 90, 1), 0.8, 1.25), 1.0)
    soft = blurred(made.astype(np.float32), 2)[..., None]
    c += (broad * grain - c) * soft
    # A shadow's a wide place darker than the land round it.
    light = c.mean(axis=2)
    near, wide = blurred(light, 14) + 1e-3, blurred(light, 170) + 1e-3
    lift = np.clip((wide / near) ** 0.55, 0.8, 2.6)[..., None]
    c = np.clip(c * lift, 0.0, 1.0)
    np.save(path, c.astype(np.float16))
    return c


def told():
    """What the picture tells of the ground, a value every `TOLD` metres:
    how dry its grass is, 0 to 1, field by field, and how far it's woods."""
    if "told" not in _kept:
        c = picture()[:, :].astype(np.float32)
        k = int(TOLD / SHOT)
        light = c.mean(axis=2)
        yellow = blurred(c[..., 0], 2) / (blurred(c[..., 1], 2) + 1e-3)
        dry = eased(0.42, 0.92, yellow)
        dark = blurred(light, 5)
        woods = (1.0 - eased(0.055, 0.09, dark)) * eased(0.0, 0.004, blurred(c[..., 1] - c[..., 2], 5))
        _kept["told"] = (dry[::k, ::k].astype(np.float32), woods[::k, ::k].astype(np.float32), k * SHOT)
    return _kept["told"]


def told_at(which, x, y):
    dry, woods, step = told()
    grid = dry if which == "dry" else woods
    i = min(max(int((y - REACH[2]) / step + 0.5), 0), grid.shape[0] - 1)
    j = min(max(int((x - REACH[0]) / step + 0.5), 0), grid.shape[1] - 1)
    return float(grid[i, j])


if __name__ == "__main__":
    for kind in KINDS:
        print(kind, len(fetch(kind)))
