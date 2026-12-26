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
import numpy as np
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
# its end; its main street runs on to the bridge.
TOWN_EDGE_EAST = 80.0
ROAD_HALF = 3.4
# The bridge's ends, and the river's middle where it passes under it.
RIVER_X = 108.0
BRIDGE = (RIVER_X - 20.0, RIVER_X + 20.0)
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
    elif d < BANK + max(0.0, h - 2.0) * 1.6:
        # Wider where it cuts through higher ground, so its sides are
        # slopes there and not cliffs.
        t = (d - BED) / (BANK + max(0.0, h - 2.0) * 1.6 - BED)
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


# Shades of grass from lush to dry, few enough apart that one passes into
# the next unseen.
SHADES = 12
# The forest floor's tint, its surface a bright orange earth: down to the
# brown of needles and moss.
FOREST_FLOOR = (0.17, 0.29, 0.34, 1)
# And where it's mossed over and hidden by crowns, as the mountains' woods
# are painted, in as many shades between.
FOREST_DEEP = (0.05, 0.165, 0.2, 1)
FOREST_SHADES = 8


def depth_in_woods(x, y):
    """How deep in the woods (x, y) is, 0 by the track to 1 at the land's
    edge, where the mountains' take over."""
    edge = min(LAND[1] - x, y - LAND[2], LAND[3] - y)
    off_track = abs(y - track_middle(x)) if x < 440 else 1e3
    deep = max(0.35 * min(1.0, off_track / 60.0), 1.0 - max(0.0, edge) / 260.0)
    return max(0.0, min(1.0, deep + 0.22 * noise.noise(Vector((x / 26.0, y / 26.0, 3.0)))))


def dryness(x, y):
    """How dry the grass at (x, y) is, 0 lush to 1 parched: lusher in the
    hollows, drier on the rises, so from above it isn't one wash of
    green."""
    n = noise.noise(Vector((x / 160.0, y / 160.0, 9.0))) + 0.5 * noise.noise(Vector((x / 45.0, y / 45.0, 3.0)))
    return max(0.0, min(1.0, 0.5 + n * 0.75))


def forest_in(x, y):
    """How far inside the forest's edge (x, y) is, in metres, below 0 in
    the open."""
    return x - FOREST_X - 34 * noise.noise(Vector((x / 60.0, y / 60.0, 5.0))) - 9 * noise.noise(
        Vector((x / 14.0, y / 14.0, 2.0)))


def grass_tint(dry):
    """The colour grass `dry` this much is tinted."""
    lush, mid, parched = (0.36, 0.5, 0.62), (0.54, 0.58, 0.72), (0.86, 0.7, 0.74)
    a, b, t = (lush, mid, dry * 2) if dry < 0.5 else (mid, parched, dry * 2 - 1)
    return tuple(p + (q - p) * t for p, q in zip(a, b)) + (1.0,)


def cut(poly, field):
    """Polygon `poly`, (x, y) points each with its `field` value along its
    edges taken as straight, split where that crosses 0: the part above
    and the part below."""
    above, below = [], []
    n = len(poly)
    f = [field(*p) for p in poly]
    for i in range(n):
        p, q, a, b = poly[i], poly[(i + 1) % n], f[i], f[(i + 1) % n]
        (above if a >= 0 else below).append(p)
        if (a >= 0) != (b >= 0):
            t = a / (a - b)
            m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            above.append(m)
            below.append(m)
    return above, below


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
            mx, my = x + step / 2, y + step / 2
            u0, v0, s = x * tile, y * tile, step * tile
            shade = "grass_%d" % min(SHADES - 1, int(dryness(mx, my) * SHADES))
            square = [(x, y), (x + step, y), (x + step, y + step), (x, y + step)]
            # What borders run through this square: along them it's cut, so
            # the bank, the bed and the forest end in curves, not steps.
            pieces = []
            rest = [square]
            for kind, field in (("bed", lambda px, py: BED + 1.0 - abs(px - river_middle(py))),
                                ("bank", lambda px, py: BANK - 3.0 + 2.5 * noise.noise(
                                    Vector((px / 9.0, py / 9.0, 7.0))) - abs(px - river_middle(py))),
                                ("forest", forest_in)):
                left = []
                for poly in rest:
                    inside, outside = cut(poly, field)
                    if len(inside) >= 3:
                        pieces.append((kind, inside))
                    if len(outside) >= 3:
                        left.append(outside)
                rest = left
            pieces += [(shade, poly) for poly in rest]
            woods = "forest_%d" % min(FOREST_SHADES - 1, int(depth_in_woods(mx, my) * FOREST_SHADES))
            pieces = [(woods if kind == "forest" else kind, poly) for kind, poly in pieces]
            if len(pieces) == 1:
                b.face([a, a + 1, c + 1, c], [(u0, v0), (u0 + s, v0), (u0 + s, v0 + s), (u0, v0 + s)],
                       m[pieces[0][0]])
                continue
            z = [b.verts[k][2] for k in (a, a + 1, c + 1, c)]

            def on(px, py):
                fx, fy = (px - x) / step, (py - y) / step
                return ((z[0] * (1 - fx) + z[1] * fx) * (1 - fy) + (z[3] * (1 - fx) + z[2] * fx) * fy)
            for kind, poly in pieces:
                k0 = b.add([(px, py, on(px, py)) for px, py in poly])
                b.face([k0 + k for k in range(len(poly))], [(px * tile, py * tile) for px, py in poly], m[kind])
    ob = b.build("land")
    common.export(os.path.join(out_dir, "land.glb"), [], [ob])


# The bridge's three openings, from one bank to the other, and the two
# piers standing in the river between them.
ARCHES = ((BRIDGE[0] + 3.0, RIVER_X - 8.0, -4.6), (RIVER_X - 5.5, RIVER_X + 5.5, -4.6), (RIVER_X + 8.0, BRIDGE[1] - 3.0, -4.6))
PIERS = ((RIVER_X - 8.0, RIVER_X - 5.5), (RIVER_X + 5.5, RIVER_X + 8.0))


# The mountains' square: how wide, and the grid it's built on.
RANGE = 7000.0
RANGE_STEP = 12.0
RANGE_MIDDLE = (190.0, 0.0)
# The river's gorge through them: how far either side of the water the
# valley's floor carries on.
GORGE = 90.0


def outside(x, y):
    """How far (x, y) is outside the valley, in metres."""
    return math.hypot(max(0.0, max(LAND[0] - x, x - LAND[1])), max(0.0, max(LAND[2] - y, y - LAND[3])))


def mountain_height(x, y):
    """The mountains ringing the valley: ridges from a ridged multifractal,
    rising from a wandering line past the land's edge to peaks over a
    kilometre high, parted north and south by the gorge the river takes."""
    out = outside(x, y)
    # Where they start rising wanders, and up the river hardly at all, so
    # the valley's floor has no square about it.
    wander = 170 + 150 * noise.noise(Vector((x / 420.0, y / 420.0, 8.0)))
    rise = max(0.0, min(1.0, (out - wander) / 900.0))
    off = abs(x - river_middle(y))
    rise *= max(0.0, min(1.0, (off - GORGE) / 420.0)) if abs(y) > LAND[3] - 60 else 1.0
    rise = rise * rise * (3 - 2 * rise)
    ridges = noise.ridged_multi_fractal(Vector((x / 900.0, y / 900.0, 0.7)), 0.9, 2.1, 6, 1.0, 2.0)
    # Gullies and spurs down the slopes, finer than the ridges.
    gullies = noise.ridged_multi_fractal(Vector((x / 180.0, y / 180.0, 4.1)), 1.0, 2.2, 3, 1.0, 2.0)
    h = (valley_height(max(LAND[0], min(LAND[1], x)), max(LAND[2], min(LAND[3], y))) * (1 - rise) +
         rise * (120 + 520 * ridges + 45 * gullies * min(1.0, out / 400.0)))
    # Rolling ground between, and the river's channel, wide enough for the
    # grid to hold.
    h += min(1.0, out / 120.0) * (1 - rise) * 9 * noise.noise(Vector((x / 140.0, y / 140.0, 6.0)))
    if out > 0 and abs(y) > LAND[3] - 1:
        t = max(0.0, min(1.0, (off - 13.0) / (30.0 + max(0.0, h) * 1.6)))
        h = -7.0 + (h + 7.0) * t * t * (3 - 2 * t)
    return h


def smooth(lo, hi, v):
    t = np.clip((v - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def spread(grid, size):
    """`grid`, values at a square grid's points, read at `size` by `size`
    texels' middles across it, straight between them."""
    n = grid.shape[0] - 1
    at = (np.arange(size) + 0.5) / size * n
    i = np.minimum(at.astype(int), n - 1)
    f = (at - i).astype(np.float32)
    rows = grid[i] * (1 - f)[:, None] + grid[i + 1] * f[:, None]
    return rows[:, i] * (1 - f)[None, :] + rows[:, i + 1] * f[None, :]


def ragged(size, cells, seed, octaves=5):
    """Noise about 0, `cells` lumps across at its broadest, each octave
    twice as fine and half as strong."""
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    strength = 1.0
    for _ in range(octaves):
        cells = min(cells, size // 2)
        out += strength * spread(rng.standard_normal((cells + 1, cells + 1)).astype(np.float32), size)
        strength *= 0.55
        cells *= 2
    return out


def on_walls(tex, x, h, metres):
    """Noise `tex` read as hung on a wall: across by `x`, up by `h`, a
    texel every `metres`, straight between them. Painted from above, a
    cliff's detail would run down it in streaks."""
    size = tex.shape[0]
    u, v = x / metres, (h + 200.0) / metres
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = (u - i).astype(np.float32), (v - j).astype(np.float32)
    i, j = i % (size - 1), j % (size - 1)
    return ((tex[j, i] * (1 - fu) + tex[j, i + 1] * fu) * (1 - fv) +
            (tex[j + 1, i] * (1 - fu) + tex[j + 1, i + 1] * fu) * fv)


def mean_colour(asset, tint=(1, 1, 1, 1)):
    """What surface `asset`, tinted, looks from too far to see its grain:
    its mean colour, linear."""
    im = common.load_image(common.surface_file(asset, "Color"))
    px = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]
    lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4).mean(axis=0)
    return lin * np.array(tint[:3], np.float32)


def painted(name, px, colour):
    """An image made from `px`, rows from the south, saved in the cache."""
    size = px.shape[0]
    im = bpy.data.images.new(name, size, size)
    if not colour:
        im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([px, np.ones((size, size), np.float32)]).astype(np.float32).ravel())
    im.filepath_raw = os.path.join(common.CACHE, name + ".jpg")
    im.file_format = "JPEG"
    im.save()
    im.pack()
    return im


def mountain_maps(heights):
    """The mountains' colour and relief, painted over their whole square:
    snow lying where it's high and not too steep, rock where it's steep,
    scree under it, forest and alpine grass below, each giving way to the
    next raggedly over a range of heights and slopes; and near the valley
    the valley's own ground, so the one runs into the other."""
    size = 4096
    step = RANGE_STEP
    gy, gx = np.gradient(heights, step)
    h = spread(heights, size)
    slope = spread(np.hypot(gx, gy), size)
    # How much each wall faces east or west rather than north or south.
    east = spread(np.abs(gx) / (np.abs(gx) + np.abs(gy) + 1e-6), size)
    n = heights.shape[0]
    x0, y0 = RANGE_MIDDLE[0] - RANGE / 2, RANGE_MIDDLE[1] - RANGE / 2
    dry = np.zeros((n, n), np.float32)
    wood = np.zeros((n, n), np.float32)
    away = np.zeros((n, n), np.float32)
    wet = np.zeros((n, n), np.float32)
    for j in range(n):
        for i in range(n):
            x, y = x0 + i * step, y0 + j * step
            dry[j, i] = dryness(x, y)
            wood[j, i] = forest_in(x, y)
            # Below 0 inside the land, where they meet and a little under it.
            away[j, i] = outside(x, y) or -min(x - LAND[0], LAND[1] - x, y - LAND[2], LAND[3] - y)
            wet[j, i] = abs(x - river_middle(y)) if abs(y) > LAND[3] - 30 else 1e4
    dry, wood, away, wet = (spread(g, size) for g in (dry, wood, away, wet))
    broad = ragged(size, 40, 1)
    fine = ragged(size, 500, 2, 3)
    grain = ragged(size, 1500, 3, 2)
    # On the cliffs, the crags' own: across by whichever way the wall runs,
    # and up by its height, its lumps some tens of metres.
    across = np.broadcast_to(((np.arange(size) + 0.5) / size * RANGE).astype(np.float32), (size, size))
    crags = on_walls(ragged(1024, 48, 4, 6), across.T, h, 1.9) * east + on_walls(
        ragged(1024, 48, 5, 6), across, h, 1.9) * (1 - east)
    cliff = smooth(0.35, 0.8, slope)
    fine = fine + (crags - fine) * cliff
    grain = grain * (1 - 0.8 * cliff)
    shades = [mean_colour("Grass004", grass_tint(k / 4)) for k in range(5)]
    d = np.clip(dry * 4, 0, 3.999)
    k = d.astype(int)
    f = (d - k)[..., None]
    lut = np.array(shades, np.float32)
    grass = lut[k] * (1 - f) + lut[k + 1] * f
    alpine = grass * np.array([0.62, 0.6, 0.55], np.float32)
    rock = mean_colour("Rock030")
    floor = mean_colour("Ground078", FOREST_FLOOR)
    colour = grass + (alpine - grass) * smooth(60, 260, h)[..., None]
    # Woods: the crowns' dark green, mottled as crowns are, thinning out up
    # the slope to a ragged tree line, and to bare floor at their edge.
    trees = smooth(-14, 14, wood) + smooth(150, 420, away) * smooth(-0.6, 0.5, broad)
    trees = np.clip(trees, 0, 1) * (1 - smooth(260, 430, h + 70 * broad)) * (1 - smooth(0.7, 1.05, slope))
    crowns = np.array([0.014, 0.027, 0.012], np.float32) * (1 + 0.6 * np.clip(grain, -1.5, 2.4))[..., None]
    under = floor + (crowns - floor) * smooth(-70, -20, away + 14 * fine)[..., None]
    colour = colour + (under - colour) * trees[..., None]
    # Rock where it's steep, banded and weathered, scree at its foot.
    steep = smooth(0.52, 0.95, slope + 0.16 * broad + 0.12 * fine)
    bands = 1 + 0.12 * np.sin((h + 26 * broad + 7 * fine) / 11.0) + 0.24 * np.clip(fine, -2.2, 2.2) + 0.1 * grain
    stone = rock * np.clip(bands, 0.35, 1.7)[..., None]
    scree = rock * np.array([1.15, 1.1, 1.0], np.float32) * np.clip(1 + 0.18 * grain, 0.5, 1.5)[..., None]
    high = smooth(300, 480, h + 60 * broad)
    colour = colour + (scree - colour) * (high * (1 - steep) * 0.85)[..., None]
    colour = colour + (stone - colour) * steep[..., None]
    # Snow, on the ledges first, filling in higher up.
    snow = smooth(430, 760, h + 110 * broad + 45 * fine) * (1 - smooth(0.75, 1.45, slope + 0.25 * fine))
    colour = colour + (np.array([0.8, 0.83, 0.88], np.float32) - colour) * snow[..., None]
    # The river's bed and banks, on up its gorge.
    bank = mean_colour("Ground106")
    colour = colour + (bank - colour) * (1 - smooth(BANK - 4, BANK + 6, wet + 4 * fine))[..., None]
    colour = np.clip(colour, 0, 1)
    encoded = np.where(colour <= 0.0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - 0.055)
    # Relief finer than the grid: rock's in crags, snow's in soft drifts,
    # woods' by the crown.
    rough = (1.1 * fine + 0.35 * grain) * (0.3 + 4.2 * steep) / (1 + slope * slope) * (1 - 0.7 * snow) + 1.6 * grain * trees
    ry, rx = np.gradient(rough.astype(np.float32), RANGE / size)
    up = 1 / np.sqrt(rx * rx + ry * ry + 1)
    relief = np.dstack([-rx * up, -ry * up, up]) * 0.5 + 0.5
    return painted("mountain_colour", encoded, True), painted("mountain_relief", relief, False)


def build_mountains(out_dir):
    b = MeshBuilder()
    size, step = RANGE, RANGE_STEP
    cx, cy = RANGE_MIDDLE
    n = int(size / step)
    heights = np.zeros((n + 1, n + 1), np.float32)
    rows = []
    # Under the valley's land a little way in from its edge, so no gap
    # shows between them, and left out further in.
    under = 2 * step
    for j in range(n + 1):
        y = cy - size / 2 + j * step
        row = []
        for i in range(n + 1):
            x = cx - size / 2 + i * step
            h = mountain_height(x, y)
            if outside(x, y) == 0.0:
                edge = min(x - LAND[0], LAND[1] - x, y - LAND[2], LAND[3] - y)
                h = min(h, land_height(x, y)) - 0.4 - min(edge, 60.0) * 0.12
            heights[j, i] = h
            row.append((x, y, h))
        rows.append(b.add(row))
    colour, relief = mountain_maps(heights)
    mat = common.material("mountains", colour=colour, normal=relief, roughness=0.92)
    for j in range(n):
        for i in range(n):
            x = cx - size / 2 + i * step
            y = cy - size / 2 + j * step
            if LAND[0] + under < x and x + step < LAND[1] - under and LAND[2] + under < y and y + step < LAND[3] - under:
                continue
            a = rows[j] + i
            c = rows[j + 1] + i
            b.face([a, a + 1, c + 1, c], [(i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n),
                                         (i / n, (j + 1) / n)], mat)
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
    ob = b.build("bridge")
    common.export(os.path.join(out_dir, "bridge.glb"), [], [ob])


# The points across the track, from one edge to the other.
TRACK_ACROSS = (-1.0, -0.6, 0.0, 0.6, 1.0)


def build_track(m, out_dir):
    """The gravel track on from the bridge into the forest, following the
    land, its edges worn ragged and its middle standing a little proud."""
    b = MeshBuilder()
    pts = []
    x = BRIDGE[1] + 0.5
    while x < 430:
        pts.append(Vector((x, track_middle(x), 0)))
        x += 1.2
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((-d.y, d.x, 0))
        row = []
        for k in TRACK_ACROSS:
            wide = 2.3 + 0.7 * noise.noise(Vector((p.x / 3.5, k * 9, 0.0))) + 0.3 * noise.noise(Vector((p.x, k * 9, 4.0)))
            # As wide as the bridge where it leaves it.
            wide += (ROAD_HALF - wide) * max(0.0, 1 - i / 8)
            q = p + side * (wide * k)
            row.append((q.x, q.y, land_height(q.x, q.y) + 0.09 * (1 - k * k) - (0.03 if abs(k) == 1 else -0.01)))
        rows.append(b.add(row))
    along = 0.0
    for i in range(len(pts) - 1):
        a, c = rows[i], rows[i + 1]
        seg = (pts[i + 1] - pts[i]).length
        for k in range(len(TRACK_ACROSS) - 1):
            u0, u1 = TRACK_ACROSS[k] * 0.85, TRACK_ACROSS[k + 1] * 0.85
            b.face([a + k, c + k, c + k + 1, a + k + 1], [(u0, along / 3), (u0, (along + seg) / 3),
                                                          (u1, (along + seg) / 3), (u1, along / 3)], m["gravel"])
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

    # The forest, out to where the mountains' own woods take over, thinning
    # out only at its edge with the meadow.
    tries = 0
    while len(placed) < 3600 and tries < 120000:
        tries += 1
        x = rng.uniform(FOREST_X - 40, LAND[1] - 4)
        y = rng.uniform(LAND[2] + 4, LAND[3] - 4)
        inside = forest_in(x, y)
        if inside < 0 or rng.random() > 0.35 + inside / 30.0 or abs(x - river_middle(y)) < BANK + 3:
            continue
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
    for (x, y) in ((82, 26), (84, -34), (83, 48), (81, 70)):
        put(trees % rng.choice(["beech_a", "beech_b"]), x, y, scale=rng.uniform(1.0, 1.25))
    # Round the town and up the hills, copses with open meadow between, a
    # few trees standing off on their own; beeches down in the valley,
    # pines higher up.
    stood = 0
    tries = 0
    while stood < 620 and tries < 60000:
        tries += 1
        x = rng.uniform(LAND[0] + 6, RIVER_X - BANK - 6)
        y = rng.uniform(LAND[2] + 6, LAND[3] - 6)
        if TOWN[0] - 6 < x < TOWN[1] + 6 and TOWN[2] - 6 < y < TOWN[3] + 6:
            continue
        gather = noise.noise(Vector((x / 75.0, y / 75.0, 12.0))) + 0.35 * noise.noise(Vector((x / 22.0, y / 22.0, 1.0)))
        if rng.random() > max(0.012, min(1.0, (gather - 0.2) * 5)) or not free(x, y, 2.4):
            continue
        cells.setdefault((int(x // 6), int(y // 6)), []).append((x, y, 2.4))
        stood += 1
        pines = 0.15 + 0.8 * max(0.0, min(1.0, land_height(x, y) / 25.0))
        kind = ["pine_a", "pine_b"] if rng.random() < pines else ["beech_a", "beech_b"]
        put(trees % rng.choice(kind), x, y, scale=rng.uniform(0.85, 1.3))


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
        **{"grass_%d" % k: sm("grass_%d" % k, "Grass004", base=grass_tint((k + 0.5) / SHADES), roughness=0.93,
                             matte=True) for k in range(SHADES)},
        **{"forest_%d" % k: sm("forest_floor_%d" % k, "Ground078", roughness=0.95, matte=True, base=tuple(
            p + (q - p) * k / (FOREST_SHADES - 1) for p, q in zip(FOREST_FLOOR, FOREST_DEEP)))
           for k in range(FOREST_SHADES)},
        "bank": sm("river_bank", "Ground106", roughness=0.9, matte=True),
        "bed": sm("river_bed", "Gravel036L", roughness=0.75, matte=True),
    }, out_dir)
    common.reset()
    build_mountains(out_dir)
    common.reset()
    build_bridge({
        "stone": sm("stone", "Bricks100"),
        "voussoir": sm("voussoir", "Bricks089"),
        "coping": sm("coping", "Concrete034", base=(0.8, 0.78, 0.74, 1)),
        "asphalt": sm("asphalt", "Asphalt026C"),
        "kerb": sm("kerb", "Concrete034"),
    }, out_dir)
    common.reset()
    track = build_track({"gravel": sm("gravel", "Gravel023", base=(0.42, 0.37, 0.31, 1), matte=True)}, out_dir)
    layout = {"props": [], "walkers": [], "river": [], "river_width": 2 * BED + 1.0}
    scatter(layout, random.Random(19))
    # The river's course, downstream from the north, its water over the bed.
    y = 2400.0
    while y >= -2400.0:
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
