# Builds the land round the old town `ww valley` shows, from ambientCG's
# CC0 surfaces: the valley floor rising into hills, a river winding across
# it east of town in a channel of gravel and earth, a stone arch bridge
# carrying the road over it, the road running on as a gravel track into a
# forest. Writes land.glb, bridge.glb and track.glb into the folder given,
# and valley.toml there placing the forest (Poly Haven's CC0 scanned
# pines, ferns, shrubs, grass, rocks and fallen wood beside the trees
# scripts/blender/trees.py grows), the river's course and the routes
# people walk. Run it as
# `blender -b --python scripts/blender/valley.py -- OUTDIR`.
#
# Blender's z is up; the engine's y is, so a point (x, y, z) here is
# (x, z, -y) there.
import bpy
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import MeshBuilder, box
from mathutils import Vector, noise

# The town's street, which town.py builds, runs along x to here.
STREET_END = 66.0
# Where the town's pavements stop going east, past the street closing
# its end, and where its main street hands over to the road to the bridge.
TOWN_EDGE_EAST = 80.0
MAIN_OUT_EAST = STREET_END + 60.0
ROAD_HALF = 3.4
# The bridge's ends, and the river's middle where it passes under it.
BRIDGE = (76.0, 116.0)
RIVER_X = 96.0
# How far the river's bed and banks reach from its middle, and the
# water's height.
BED = 8.0
BANK = 22.0
WATER = -4.2
# The forest begins past the river.
FOREST_X = 128.0
# The land's extent, west to east then south to north; and the town's,
# which town.py builds on it and which stays level.
LAND = (-458.0, 640.0, -520.0, 520.0)
TOWN = (-236.0, 84.0, -92.0, 92.0)


def engine(p):
    return (round(p[0], 3), round(p[2], 3), round(-p[1], 3))


def river_middle(y):
    """The river's middle along x, where it crosses y."""
    return RIVER_X + 11.0 * math.sin(y / 75.0) + 4.0 * math.sin(y / 23.0)


def track_middle(x):
    """The track's middle along y, past the bridge."""
    return 18.0 * math.sin((x - BRIDGE[1]) / 90.0) * min(1.0, max(0.0, (x - BRIDGE[1]) / 40.0))


def valley_height(x, y):
    far = abs(y - 10.0)
    rise = max(0.0, min(1.0, (far - 120.0) / 330.0))
    rise = rise * rise * (3 - 2 * rise)
    hills = 60.0 + 50.0 * noise.noise(Vector((x / 380.0, y / 380.0, 0.3)))
    # The forest's floor rolls gently; the town's stays flat.
    roll_in = max(0.0, min(1.0, (x - FOREST_X) / 60.0)) + max(0.0, min(1.0, (far - 40.0) / 60.0))
    out_of_town = max(TOWN[0] - x, x - TOWN[1], TOWN[2] - y, y - TOWN[3])
    roll_in = min(roll_in, max(0.0, min(1.0, out_of_town / 30.0)))
    roll = 2.2 * noise.noise(Vector((x / 55.0, y / 55.0, 1.7))) * min(roll_in, 1.0)
    return rise * hills + roll


def land_height(x, y):
    """The land's height at (x, y): the valley, cut by the river's channel,
    level along the road."""
    h = valley_height(x, y)
    d = abs(x - river_middle(y))
    if d < BED:
        h = -5.6 + 0.9 * (d / BED) ** 2
    elif d < BANK:
        t = (d - BED) / (BANK - BED)
        t = t * t * (3 - 2 * t)
        h = min(h, -4.7 + (h + 4.7) * t)
    # The road's line stays level with the street up to the bridge, and
    # earth is banked up to carry it onto each end.
    if abs(y) < ROAD_HALF + 3 and x < BRIDGE[0]:
        near = max(0.0, min(1.0, (abs(y) - ROAD_HALF) / 3.0))
        h = h * near - 0.03 * (1 - near)
    for end, inward in ((BRIDGE[0], 1), (BRIDGE[1], -1)):
        into = (x - end) * inward
        if into < 4.0 and abs(y) < ROAD_HALF + 14:
            fill = -0.05 - max(0.0, abs(y) - ROAD_HALF - 2) * 0.55 - max(0.0, into) * 0.9 - max(0.0, -into - 4) * 0.4
            h = max(h, fill)
    return h - 0.02


def land_kind(x, y):
    d = abs(x - river_middle(y))
    if d < BED + 1.0:
        return "bed"
    if d < BANK - 3.0:
        return "bank"
    if x > FOREST_X + 20 * noise.noise(Vector((x / 40.0, y / 40.0, 5.0))):
        return "forest"
    # Grass in patches: lusher in the hollows, drier on the rises, a
    # meadow's mix between, so from above it isn't one wash of green.
    n = noise.noise(Vector((x / 160.0, y / 160.0, 9.0))) + 0.5 * noise.noise(Vector((x / 45.0, y / 45.0, 3.0)))
    if n > 0.35:
        return "dry"
    if n < -0.3:
        return "lush"
    return "grass"


def build_land(m, out_dir):
    b = MeshBuilder()
    x0, x1, y0, y1 = LAND
    step = 3.0
    nx = int((x1 - x0) / step)
    ny = int((y1 - y0) / step)
    rows = []
    for j in range(ny + 1):
        y = y0 + j * step
        rows.append(b.add([(x0 + i * step, y, land_height(x0 + i * step, y)) for i in range(nx + 1)]))
    tile = 1.0 / 3.0
    for j in range(ny):
        for i in range(nx):
            a = rows[j] + i
            c = rows[j + 1] + i
            x = x0 + i * step
            y = y0 + j * step
            kind = land_kind(x + step / 2, y + step / 2)
            u0, v0, s = x * tile, y * tile, step * tile
            b.face([a, a + 1, c + 1, c], [(u0, v0), (u0 + s, v0), (u0 + s, v0 + s), (u0, v0 + s)], m[kind])
    ob = b.build("land")
    common.export(os.path.join(out_dir, "land.glb"), [], [ob])


# The bridge's three openings, from one bank to the other, and the two
# piers standing in the river between them.
ARCHES = ((BRIDGE[0] + 3.0, 88.0, -4.6), (90.5, 101.5, -4.6), (104.0, BRIDGE[1] - 3.0, -4.6))
PIERS = ((88.0, 90.5), (101.5, 104.0))


def mountain_height(x, y):
    """The mountains ringing the valley: ridges from a ridged multifractal,
    rising from the land's edge to peaks over a kilometre high."""
    dx = max(0.0, max(LAND[0] - x, x - LAND[1]))
    dy = max(0.0, max(LAND[2] - y, y - LAND[3]))
    out = math.hypot(dx, dy)
    rise = max(0.0, min(1.0, out / 900.0))
    rise = rise * rise * (3 - 2 * rise)
    ridges = noise.ridged_multi_fractal(Vector((x / 900.0, y / 900.0, 0.7)), 0.9, 2.1, 6, 1.0, 2.0)
    # Gullies and spurs down the slopes, finer than the ridges.
    gullies = noise.ridged_multi_fractal(Vector((x / 180.0, y / 180.0, 4.1)), 1.0, 2.2, 3, 1.0, 2.0)
    return (valley_height(max(LAND[0], min(LAND[1], x)), max(LAND[2], min(LAND[3], y))) * (1 - rise) +
            rise * (120 + 520 * ridges + 45 * gullies * min(1.0, out / 400.0)))


def build_mountains(m, out_dir):
    b = MeshBuilder()
    size = 7000.0
    step = 12.0
    cx, cy = 190.0, 0.0
    n = int(size / step)
    heights = []
    rows = []
    for j in range(n + 1):
        y = cy - size / 2 + j * step
        row = []
        hs = []
        for i in range(n + 1):
            x = cx - size / 2 + i * step
            inside = LAND[0] + 10 < x < LAND[1] - 10 and LAND[2] + 10 < y < LAND[3] - 10
            h = -60.0 if inside else mountain_height(x, y)
            row.append((x, y, h))
            hs.append(h)
        rows.append(b.add(row))
        heights.append(hs)
    tile = 1.0 / 6.0
    for j in range(n):
        for i in range(n):
            x = cx - size / 2 + i * step
            y = cy - size / 2 + j * step
            if LAND[0] + 10 < x + step and x < LAND[1] - 10 and LAND[2] + 10 < y + step and y < LAND[3] - 10:
                continue
            h = [heights[j][i], heights[j][i + 1], heights[j + 1][i + 1], heights[j + 1][i]]
            slope = max(abs(h[1] - h[0]), abs(h[3] - h[0]), abs(h[2] - h[1]), abs(h[2] - h[3])) / step
            top = sum(h) / 4
            # Snow above the tree line's height where it can lie, bare rock
            # where it's too steep, alpine grass on the gentler slopes.
            kind = "snow" if top > 460 + 80 * noise.noise(Vector((x / 300, y / 300, 2.0))) and slope < 1.1 else (
                "rock" if slope > 0.62 else "alpine")
            a = rows[j] + i
            c = rows[j + 1] + i
            u0, v0, s = x * tile, y * tile, step * tile
            b.face([a, a + 1, c + 1, c], [(u0, v0), (u0 + s, v0), (u0 + s, v0 + s), (u0, v0 + s)], m[kind])
    ob = b.build("mountains")
    common.export(os.path.join(out_dir, "mountains.glb"), [], [ob])


def arch_under(x):
    """The arches' underside at x, or None where no opening is."""
    for a0, a1, spring in ARCHES:
        if a0 < x < a1:
            half = (a1 - a0) / 2
            t = (x - (a0 + a1) / 2) / half
            rise = 1.0 + 0.32 * (a1 - a0) / 2
            # Round-headed, its haunches steep, springing above the water.
            return spring + rise * math.sqrt(max(0.0, 1 - t * t)) ** 0.8
    return None


def build_bridge(m, out_dir):
    b = MeshBuilder()
    deck = 0.15
    width = ROAD_HALF + 1.6
    top = deck + 0.95
    step = 0.5
    xs = []
    x = BRIDGE[0]
    while x <= BRIDGE[1] + 1e-6:
        xs.append(x)
        x += step
    # Each face of the bridge, its stone from the parapet's top down to the
    # arch or, past it, into the banks.
    for side in (1, -1):
        y = side * width
        for x, nx in zip(xs, xs[1:]):
            u0 = arch_under(x)
            u1 = arch_under(nx)
            b0 = u0 if u0 is not None else -7.5
            b1 = u1 if u1 is not None else -7.5
            s = b.add([(x, y, b0), (nx, y, b1), (nx, y, top), (x, y, top)])
            idx = [s, s + 1, s + 2, s + 3] if side < 0 else [s + 1, s, s + 3, s + 2]
            uv = [(x * 0.33, b0 * 0.33), (nx * 0.33, b1 * 0.33), (nx * 0.33, top * 0.33), (x * 0.33, top * 0.33)]
            if side > 0:
                uv = [uv[1], uv[0], uv[3], uv[2]]
            b.face(idx, uv, m["stone"])
    # The arch's underside, and a ring of larger stones round each face.
    for x, nx in zip(xs, xs[1:]):
        u0 = arch_under(x)
        u1 = arch_under(nx)
        if u0 is None or u1 is None:
            continue
        s = b.add([(x, -width, u0), (x, width, u0), (nx, width, u1), (nx, -width, u1)])
        b.face([s, s + 1, s + 2, s + 3], [(x * 0.33, -width * 0.33), (x * 0.33, width * 0.33),
                                          (nx * 0.33, width * 0.33), (nx * 0.33, -width * 0.33)], m["stone"])
        for side in (1, -1):
            y = side * (width + 0.06)
            s = b.add([(x, y, u0), (nx, y, u1), (nx, y, u1 + 0.75), (x, y, u0 + 0.75)])
            idx = [s, s + 1, s + 2, s + 3] if side < 0 else [s + 1, s, s + 3, s + 2]
            b.face(idx, [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)], m["voussoir"])
    # Each pier carried down into the river bed, a pointed cutwater either
    # side breaking the current, capped where it meets the arches.
    for p0, p1 in PIERS:
        box(b, (p0, -width, -7.5), (p1, width, -4.4), m["stone"], 0.33)
        mid = (p0 + p1) / 2
        for side in (1, -1):
            y0 = side * width
            tip = side * (width + 2.2)
            s = b.add([(p0, y0, -7.5), (p1, y0, -7.5), (mid, tip, -7.5), (p0, y0, -3.6), (p1, y0, -3.6), (mid, tip, -3.6)])
            faces = [(0, 2, 5, 3), (2, 1, 4, 5), (3, 5, 4, 3)] if side > 0 else [(2, 0, 3, 5), (1, 2, 5, 4), (5, 3, 4, 5)]
            for f in faces[:2]:
                b.face([s + i for i in f], [(0, 0), (1, 0), (1, 1.3), (0, 1.3)], m["stone"])
            b.face([s + 3, s + 5, s + 4] if side > 0 else [s + 3, s + 4, s + 5], [(0, 0), (0.5, 1), (1, 0)], m["coping"])
    # The deck's road, kerbs, and parapets with coping stones along the top.
    box(b, (BRIDGE[0] - 0.5, -ROAD_HALF, -0.4), (BRIDGE[1] + 0.5, ROAD_HALF, 0.0), m["asphalt"], 0.25)
    for side in (1, -1):
        ka, kb = sorted((side * ROAD_HALF, side * (width - 0.45)))
        box(b, (BRIDGE[0] - 0.5, ka, -0.4), (BRIDGE[1] + 0.5, kb, deck), m["kerb"], 0.5)
        pa, pb = sorted((side * (width - 0.45), side * width))
        box(b, (BRIDGE[0], pa, deck), (BRIDGE[1], pb, top), m["stone"], 0.33)
        ca, cb = sorted((side * (width - 0.5), side * (width + 0.05)))
        x = BRIDGE[0]
        while x < BRIDGE[1]:
            box(b, (x, ca, top), (min(x + 0.9, BRIDGE[1]), cb, top + 0.17), m["coping"], 0.6)
            x += 0.92
        for px in (BRIDGE[0], BRIDGE[1] - 0.9):
            box(b, (px, ca - 0.05, deck), (px + 0.9, cb + 0.05, deck + 1.45), m["stone"], 0.5)
    # The road on from the town's street to the bridge.
    box(b, (MAIN_OUT_EAST, -ROAD_HALF, -0.4), (BRIDGE[0] - 0.5, ROAD_HALF, 0.0), m["asphalt"], 0.25)
    ob = b.build("bridge")
    common.export(os.path.join(out_dir, "bridge.glb"), [], [ob])


def build_track(m, out_dir):
    """The gravel track on from the bridge into the forest, following the
    land."""
    b = MeshBuilder()
    pts = []
    x = BRIDGE[1] + 0.5
    while x < 430:
        pts.append(Vector((x, track_middle(x), 0)))
        x += 3.0
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((-d.y, d.x, 0))
        row = []
        for k in (-1, 1):
            q = p + side * (2.6 * k)
            row.append((q.x, q.y, land_height(q.x, q.y) + 0.06))
        rows.append(b.add(row))
    along = 0.0
    for i in range(len(pts) - 1):
        a, c = rows[i], rows[i + 1]
        seg = (pts[i + 1] - pts[i]).length
        b.face([a, c, c + 1, a + 1], [(0, along / 3), (0, (along + seg) / 3), (1.7, (along + seg) / 3),
                                      (1.7, along / 3)], m["gravel"])
        along += seg
    ob = b.build("track")
    common.export(os.path.join(out_dir, "track.glb"), [], [ob])
    return pts


def scatter(layout, rng):
    """The forest past the river, and what grows along the banks and in the
    meadow between town and river."""
    def put(path, x, y, yaw=None, scale=1.0, sink=0.0):
        layout["props"].append((path, engine((x, y, land_height(x, y) - sink)),
                                rng.uniform(0, 360) if yaw is None else yaw, scale))

    def ph(name):
        return "fun-out/polyhaven/%s/%s_1k.gltf" % (name, name)
    trees = "assets/models/valley/trees/%s.glb"
    placed = []

    # Trees placed so far by 6 m cell, so a spot's neighbours are found
    # without looking at every tree.
    cells = {}

    def free(x, y, gap):
        cx, cy = int(x // 6), int(y // 6)
        for i in (cx - 1, cx, cx + 1):
            for j in (cy - 1, cy, cy + 1):
                for (px, py, pg) in cells.get((i, j), ()):
                    if (px - x) ** 2 + (py - y) ** 2 < (gap + pg) ** 2:
                        return False
        return True

    tries = 0
    while len(placed) < 2600 and tries < 80000:
        tries += 1
        x = rng.uniform(FOREST_X + 6, 560)
        y = rng.uniform(-420, 420)
        if abs(y - track_middle(x)) < 6 or not free(x, y, 2.6):
            continue
        placed.append((x, y, 2.6))
        cells.setdefault((int(x // 6), int(y // 6)), []).append((x, y, 2.6))
        kind = rng.random()
        if kind < 0.9:
            # Pines, each drawn lighter with distance from its own models.
            put(trees % rng.choice(["pine_a", "pine_b"]), x, y, scale=rng.uniform(0.85, 1.3))
        else:
            put(trees % rng.choice(["beech_a", "beech_b"]), x, y, scale=rng.uniform(0.9, 1.2))
    for _ in range(420):
        put(ph("fern_02"), rng.uniform(FOREST_X, 480), rng.uniform(-300, 300), scale=rng.uniform(0.8, 1.4))
    for _ in range(90):
        put(ph("shrub_02"), rng.uniform(FOREST_X - 10, 480), rng.uniform(-300, 300), scale=rng.uniform(0.7, 1.2))
    for _ in range(45):
        put(ph("rock_moss_set_01"), rng.uniform(FOREST_X, 480), rng.uniform(-300, 300),
            scale=rng.uniform(0.8, 1.6), sink=0.1)
    for _ in range(14):
        put(ph("dead_tree_trunk"), rng.uniform(FOREST_X + 10, 450), rng.uniform(-280, 280), sink=0.15)
    for _ in range(18):
        put(ph("tree_stump_01"), rng.uniform(FOREST_X, 450), rng.uniform(-280, 280), sink=0.05)
    # Boulders and grass along the river's banks.
    for _ in range(26):
        y = rng.uniform(-260, 260)
        if abs(y) < 8:
            continue
        x = river_middle(y) + rng.choice([-1, 1]) * rng.uniform(BED - 1, BANK - 4)
        put(ph("boulder_01"), x, y, scale=rng.uniform(0.4, 0.9), sink=0.3)
    for _ in range(260):
        y = rng.uniform(-260, 260)
        if abs(y) < 6:
            continue
        x = river_middle(y) + rng.choice([-1, 1]) * rng.uniform(BED + 1, BANK + 6)
        put(ph("grass_medium_02"), x, y, scale=rng.uniform(0.8, 1.3))
    # The meadow between town and river, a few beeches standing in it.
    for _ in range(220):
        x = rng.uniform(TOWN_EDGE_EAST, RIVER_X - BANK)
        y = rng.uniform(-120, 120)
        if abs(y) < ROAD_HALF + 4:
            continue
        put(ph("grass_medium_01" if rng.random() < 0.3 else "grass_medium_02"), x, y, scale=rng.uniform(0.8, 1.3))
    for (x, y) in ((92, 26), (96, -34), (99, 48), (90, 70)):
        put(trees % rng.choice(["beech_a", "beech_b"]), x, y, scale=rng.uniform(1.0, 1.25))
    # Further off, round the town and up the hills, scanned pines, whose
    # detail holds at any distance.
    for _ in range(260):
        x = rng.uniform(LAND[0] + 10, STREET_END + 20)
        y = rng.uniform(LAND[2] + 20, LAND[3] - 20)
        if TOWN[0] - 6 < x < TOWN[1] + 6 and TOWN[2] - 6 < y < TOWN[3] + 6:
            continue
        put(trees % rng.choice(["pine_a", "pine_b"]), x, y, scale=rng.uniform(0.9, 1.3))


def write_layout(out_dir, layout):
    lines = ["# Where `ww valley` places what scripts/blender/valley.py made.",
             'name = "valley"', "spawn = [0.0, 0.0, 0.0]", ""]
    for model, at, yaw, scale in layout["props"]:
        lines += ["[[prop]]", 'model = "%s"' % model, "at = [%s, %s, %s]" % at,
                  "turn = [0.0, %s, 0.0]" % round(yaw, 2), "scale = %s" % round(scale, 3), "solid = false", ""]
    for person, route in layout["walkers"]:
        pts = ", ".join("[%s, %s, %s]" % p for p in route)
        lines += ["[[walker]]", "person = %d" % person, "route = [%s]" % pts, ""]
    pts = ", ".join("[%s, %s, %s]" % p for p in layout["river"])
    lines += ["[river]", "width = %s" % layout["river_width"], "course = [%s]" % pts, ""]
    open(os.path.join(out_dir, "valley.toml"), "w", newline="\n").write("\n".join(lines))


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(out_dir, exist_ok=True)
    sm = common.surface_material
    common.reset()
    build_land({
        "grass": sm("grass", "Grass004", roughness=0.92, matte=True),
        "forest": sm("forest_floor", "Ground078", base=(0.42, 0.44, 0.34, 1), roughness=0.95, matte=True),
        "dry": sm("grass_dry", "Grass004", base=(0.92, 0.85, 0.6, 1), roughness=0.95, matte=True),
        "lush": sm("grass_lush", "Grass004", base=(0.7, 0.85, 0.62, 1), roughness=0.92, matte=True),
        "bank": sm("river_bank", "Ground106", roughness=0.9, matte=True),
        "bed": sm("river_bed", "Gravel036L", roughness=0.75, matte=True),
    }, out_dir)
    common.reset()
    build_mountains({
        "rock": sm("mountain_rock", "Rock030", roughness=0.85, matte=True),
        "alpine": sm("alpine", "Grass004", base=(0.62, 0.66, 0.5, 1), roughness=0.95, matte=True),
        "snow": sm("snow", "Snow015", roughness=0.6, matte=True),
    }, out_dir)
    common.reset()
    build_bridge({
        "stone": sm("stone", "Bricks100"),
        "voussoir": sm("voussoir", "Bricks089"),
        "coping": sm("coping", "Concrete034", base=(0.8, 0.78, 0.74, 1)),
        "asphalt": sm("asphalt", "Asphalt026C"),
        "kerb": sm("kerb", "Concrete034"),
    }, out_dir)
    common.reset()
    track = build_track({"gravel": sm("gravel", "Gravel023")}, out_dir)
    layout = {"props": [], "walkers": [], "river": [], "river_width": 2 * BED + 1.0}
    scatter(layout, random.Random(19))
    # The river's course, downstream from the north, its water over the bed.
    y = 520.0
    while y >= -520.0:
        layout["river"].append(engine((river_middle(y), y, WATER)))
        y -= 8.0
    # People walk the town's pavements, up one side and back down the
    # other, crossing at the street's ends.
    half, x0, x1 = 3.4, -62.0, 62.0
    walk = random.Random(5)
    for k in range(16):
        side = 1 if k % 2 == 0 else -1
        lane = half + 0.8 + walk.uniform(0, 1.6)
        start = x0 + 4 + walk.uniform(0, x1 - x0 - 8)
        # Some walk the whole street and back, crossing at its ends; others
        # stroll a stretch of it and turn.
        if k % 3 == 0:
            a = walk.uniform(x0 + 6, 0)
            b = a + walk.uniform(25, 55)
            route = [(a, side * lane, 0), (b, side * lane, 0), (b, side * (lane + 0.4), 0), (a, side * (lane + 0.4), 0)]
        else:
            route = [(start, side * lane, 0), (x1 - 4, side * lane, 0), (x1 - 4, -side * lane, 0),
                     (x0 + 4, -side * lane, 0), (x0 + 4, side * lane, 0)]
        layout["walkers"].append((k, [engine(p) for p in route]))
    write_layout(out_dir, layout)
    print("VALLEY", len(layout["props"]), "props", len(layout["walkers"]), "walkers", len(track), "track points")


main()
