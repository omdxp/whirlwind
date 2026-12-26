# Builds the land round the old town `ww valley` shows, from ambientCG's
# CC0 surfaces: the valley floor rising into hills, a river winding across
# it east of town in a channel of gravel and earth, a stone arch bridge
# carrying the road over it, the road running on as a gravel track into a
# forest. Writes land.glb, bridge.glb and track.glb into the folder given,
# and valley.toml there placing the forest (Poly Haven's CC0 scanned
# pines, ferns, shrubs, grass, rocks and fallen wood beside the trees
# scripts/blender/trees.py grows) and the river's course. Run it as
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
import polyhaven
import streets
from common import MeshBuilder, box
from terrain import (BANK, BED, BRIDGE, FOREST_X, LAND, QUAY, QUAY_REACH, RIVER_X, ROAD_HALF, TOWN, WATER, land_height,
                     on_quay, river_middle, valley_height)
from mathutils import Vector, noise

def engine(p):
    return (round(p[0], 3), round(p[2], 3), round(-p[1], 3))


def track_middle(x):
    """The track's middle along y, past the bridge."""
    return 18.0 * math.sin((x - BRIDGE[1]) / 90.0) * min(1.0, max(0.0, (x - BRIDGE[1]) / 40.0))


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
    town = streets.Town(QUAY_REACH)

    def gravelled(px, py):
        # Gravel over the bed and up out of the water a stride or two, in
        # and out along the shore, and right to the quay's wall.
        off = px - river_middle(py)
        if off < 0 and abs(py) < QUAY_REACH + 3:
            return 1.0
        return BED + 4.8 + 2.4 * noise.noise(Vector((px / 5.0, py / 5.0, 3.0))) - abs(off)

    def unpaved(px, py):
        return town.paved((px, py)) if town.near(px, py) else 1.0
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
            if town.near(mx, my):
                # What the town paves is its own ground.
                left = cut(square, unpaved)[0]
                if len(left) < 3:
                    continue
                rest = [left]
            whole = rest[0] is square
            for kind, field in (("bed", gravelled),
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
            if len(pieces) == 1 and whole:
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
    # What borders cut is lit as the whole ground is: each point by the
    # slope round it, not by its own piece's.
    normals = []
    for v in ob.data.vertices:
        x, y = v.co.x, v.co.y
        i, j = min(max(int((x - x0) / step), 0), nx - 1), min(max(int((y - y0) / step), 0), ny - 1)
        fx, fy = (x - x0) / step - i, (y - y0) / step - j
        n = Vector((0, 0, 0))
        for di, dj, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            gi, gj = i + di, j + dj
            west, east = b.verts[rows[gj] + max(gi - 1, 0)][2], b.verts[rows[gj] + min(gi + 1, nx)][2]
            south, north = b.verts[rows[max(gj - 1, 0)] + gi][2], b.verts[rows[min(gj + 1, ny)] + gi][2]
            n += k * Vector((west - east, south - north, 2 * step)).normalized()
        normals.append(n.normalized())
    ob.data.normals_split_custom_set_from_vertices(normals)
    common.export(os.path.join(out_dir, "land.glb"), [], [ob])


# The bridge's three openings between its end walls and the two piers
# standing in the river, where their arches spring from, and how high each
# rises over that.
ARCHES = ((BRIDGE[0] + 3.06, RIVER_X - 8.0, 1.85), (RIVER_X - 5.5, RIVER_X + 5.5, 2.3), (RIVER_X + 8.0, BRIDGE[1] - 3.0, 1.85))
PIERS = ((RIVER_X - 8.0, RIVER_X - 5.5), (RIVER_X + 5.5, RIVER_X + 8.0))
SPRING = -3.6
# Up to here the river keeps its stone dark and wet.
WET = -3.92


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


def arch_ring(arch, out=0.0):
    """The points of `arch`'s underside, or of a line `out` metres over it,
    from one foot over to the other, closer together at its haunches."""
    a0, a1, rise = arch
    half, mid = (a1 - a0) / 2, (a0 + a1) / 2
    points = []
    for k in range(ARCH_STONES * 2 + 1):
        t = math.pi * k / (ARCH_STONES * 2)
        x, z = -math.cos(t) * half, math.sin(t) * rise
        # Out along the curve's own normal.
        nx, nz = x / (half * half), z / (rise * rise)
        n = math.hypot(nx, nz)
        points.append((mid + x + nx / n * out, SPRING + z + nz / n * out))
    return points


# Wedge stones round each arch, an odd number so one's its keystone.
ARCH_STONES = 27


def build_bridge(m, out_dir):
    b = MeshBuilder()
    deck = 0.15
    width = ROAD_HALF + 1.6
    top = deck + 0.95
    foot = -7.5

    def quad(points, uv, mat, facing):
        """A face over `points`, turned so it's seen from the way `facing`
        points."""
        p = [Vector(q) for q in points]
        if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(facing)) < 0:
            points, uv = points[::-1], uv[::-1]
        s = b.add(points)
        b.face([s + k for k in range(len(points))], uv, m[mat])

    def wall(p, q, z0, z1, facing, mat="stone", u0=0.0):
        """An upright wall from `p` to `q`, its foot wet where it's low."""
        long = math.dist(p, q)
        for lo, hi, what in ((z0, min(z1, WET), "wet_stone"), (max(z0, WET), z1, mat)):
            if hi - lo > 1e-4:
                quad([(*p, lo), (*q, lo), (*q, hi), (*p, hi)],
                     [(u0, lo * 0.33), (u0 + long * 0.33, lo * 0.33), (u0 + long * 0.33, hi * 0.33), (u0, hi * 0.33)],
                     what, facing)

    solid = ((BRIDGE[0], ARCHES[0][0]), PIERS[0], PIERS[1], (ARCHES[2][1], BRIDGE[1]))
    for side in (1, -1):
        y = side * width
        out = (0, side, 0)
        # The stone over each arch, up to the string course under the
        # parapet, and what's solid between them down to the bed.
        for arch in ARCHES:
            ring = arch_ring(arch)
            for (x, z), (nx, nz) in zip(ring, ring[1:]):
                quad([(x, y, z), (nx, y, nz), (nx, y, top), (x, y, top)],
                     [(x * 0.33, z * 0.33), (nx * 0.33, nz * 0.33), (nx * 0.33, top * 0.33), (x * 0.33, top * 0.33)],
                     "stone", out)
        for x0, x1 in solid:
            wall((x0, y), (x1, y), foot, top, out, u0=x0 * 0.33)
    for arch in ARCHES:
        ring = arch_ring(arch)
        # The vault, its stones laid in courses round the curve.
        along = 0.0
        for (x, z), (nx, nz) in zip(ring, ring[1:]):
            on = along + math.hypot(nx - x, nz - z)
            quad([(x, -width, z), (x, width, z), (nx, width, nz), (nx, -width, nz)],
                 [(-width * 0.4, along * 0.4), (width * 0.4, along * 0.4), (width * 0.4, on * 0.4), (-width * 0.4, on * 0.4)],
                 "stone", ((arch[0] + arch[1]) / 2 - (x + nx) / 2, 0, SPRING - 1 - (z + nz) / 2))
            along = on
        # What it stands on, down each side of the opening, a ledge of
        # dressed stone running along where it springs.
        for x, way in ((arch[0], 1), (arch[1], -1)):
            wall((x, -width), (x, width), foot, SPRING, (way, 0, 0))
            x0, x1 = sorted((x - way * 0.02, x + way * 0.09))
            box(b, (x0, -width - 0.09, SPRING - 0.2), (x1, width + 0.09, SPRING), m["dressed"], 0.5)
        # Wedge stones round each face, standing a little proud of it and
        # none quite like the next, the middle one taller.
        inner = arch_ring(arch, -0.015)
        for k in range(ARCH_STONES):
            r = random.Random(int(arch[0] * 7) * 100 + k)
            key = k == ARCH_STONES // 2
            outer = arch_ring(arch, 0.78 if key else 0.56 + 0.05 * r.random())
            proud = width + (0.13 if key else 0.06 + 0.025 * r.random())
            i = k * 2
            gap = 0.035
            lo = [tuple(p + (q - p) * t for p, q in zip(inner[i], inner[i + 2])) for t in (gap, 0.5, 1 - gap)]
            hi = [tuple(p + (q - p) * t for p, q in zip(outer[i], outer[i + 2])) for t in (gap, 0.5, 1 - gap)]
            lo[1], hi[1] = inner[i + 1], outer[i + 1]
            u, v = r.random(), r.random()
            for side in (1, -1):
                back, front = side * (width - 0.02), side * proud
                for j in (0, 1):
                    quad([(lo[j][0], front, lo[j][1]), (lo[j + 1][0], front, lo[j + 1][1]),
                          (hi[j + 1][0], front, hi[j + 1][1]), (hi[j][0], front, hi[j][1])],
                         [(u + 0.1 * j, v), (u + 0.1 + 0.1 * j, v), (u + 0.1 + 0.1 * j, v + 0.35), (u + 0.1 * j, v + 0.35)],
                         "dressed", (0, side, 0))
                    for row, sign in ((lo, -1), (hi, 1)):
                        p, q = row[j], row[j + 1]
                        mx, mz = (p[0] + q[0]) / 2 - (arch[0] + arch[1]) / 2, (p[1] + q[1]) / 2 - SPRING + 0.5
                        quad([(p[0], back, p[1]), (q[0], back, q[1]), (q[0], front, q[1]), (p[0], front, p[1])],
                             [(u, v), (u + 0.1, v), (u + 0.1, v + 0.05), (u, v + 0.05)], "dressed", (sign * mx, 0, sign * mz))
                for p, q, way in ((lo[0], hi[0], -1), (lo[2], hi[2], 1)):
                    across = Vector((q[1] - p[1], 0, -(q[0] - p[0]))) * way
                    quad([(p[0], back, p[1]), (q[0], back, q[1]), (q[0], front, q[1]), (p[0], front, p[1])],
                         [(u, v), (u + 0.35, v), (u + 0.35, v + 0.05), (u, v + 0.05)], "dressed", across)
    # A pointed cutwater either side of each pier, breaking the current,
    # under a cap of stone sloping back to the face.
    for p0, p1 in PIERS:
        mid = (p0 + p1) / 2
        for side in (1, -1):
            y, tip = side * width, side * (width + 2.2)
            shoulder, peak = -3.05, -2.0
            for x, way in ((p0, -1), (p1, 1)):
                wall((x, y), (mid, tip), foot, shoulder, (way * 2.2, side * 1.25, 0))
            # The cap overhangs what it covers by a hand's breadth.
            e = 0.1
            corners = [(p0 - e, y, shoulder), (mid, tip + side * e * 1.6, shoulder), (p1 + e, y, shoulder)]
            low = [(x, yy, z - 0.16) for x, yy, z in corners]
            apex = (mid, y, peak)
            for i, way in ((0, -1), (1, 1)):
                p, q = corners[i], corners[i + 1]
                quad([low[i], low[i + 1], q, p], [(0, 0), (1.2, 0), (1.2, 0.08), (0, 0.08)], "dressed", (way * 2.2, side * 1.25, 0))
                quad([p, q, apex], [(0, 0), (1.2, 0), (0.6, 0.9)], "dressed", (way * 2.2, side * 1.25, 2.5))
            quad([low[0], low[1], low[2]], [(0, 0), (0.6, 1), (1.2, 0)], "dressed", (0, 0, -1))
    # A string course along each face under the parapet.
    for side in (1, -1):
        ya, yb = sorted((side * (width - 0.02), side * (width + 0.1)))
        box(b, (BRIDGE[0], ya, -0.2), (BRIDGE[1], yb, 0.0), m["dressed"], 0.4)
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
        if name not in fetched:
            fetched.add(name)
            polyhaven.fetch(name, os.path.join(common.HERE, "..", "..", "fun-out", "polyhaven"))
        return "fun-out/polyhaven/%s/%s_1k.gltf" % (name, name)

    def on_the_quay(x, y):
        return x < river_middle(y) and on_quay(y)
    fetched = set()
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
        if on_the_quay(x, y):
            continue
        put(ph("boulder_01"), x, y, scale=rng.uniform(0.4, 0.9), sink=0.3)
    # And in the stream, in twos and threes, for it to break over.
    for group in (-104, -78, -50, -31, 24, 47, 72, 101):
        for _ in range(rng.randint(2, 4)):
            y = group + rng.uniform(-4, 4)
            x = river_middle(y) + rng.uniform(1.0, BED + 1.5)
            put(ph("boulder_01"), x, y, scale=rng.uniform(0.8, 1.6), sink=-0.4)
    for _ in range(420):
        y = rng.uniform(-260, 260)
        if abs(y) < 6:
            continue
        x = river_middle(y) + rng.choice([-1, 1]) * rng.uniform(BED + 1, BANK + 6)
        if on_the_quay(x, y):
            continue
        put(ph("grass_medium_02"), x, y, scale=rng.uniform(0.8, 1.3))
    # What grows under the trees along the track, where it's walked past:
    # grass and ferns in drifts, nettles, saplings, moss and fallen wood.
    for _ in range(5200):
        x = rng.uniform(BRIDGE[1] + 3, 330)
        off = rng.choice([-1, 1]) * (3.1 + abs(rng.gauss(0, 13)))
        y = track_middle(x) + off
        drift = noise.noise(Vector((x / 9.0, y / 9.0, 4.0))) + 0.4 * noise.noise(Vector((x / 3.0, y / 3.0, 8.0)))
        if abs(x - river_middle(y)) < BANK - 2 or drift < rng.uniform(-0.35, 0.35):
            continue
        kind = rng.random() + drift * 0.3
        what, size = (("grass_medium_01", (0.7, 1.3)) if kind < 0.42 else ("grass_medium_02", (0.7, 1.3)) if kind < 0.72 else
                      ("fern_02", (0.6, 1.3)) if kind < 0.97 else ("nettle_plant", (0.8, 1.3)) if kind < 1.03 else
                      ("shrub_01", (0.6, 1.0)))
        put(ph(what), x, y, scale=rng.uniform(*size), sink=0.02)
    for what, many, size in (("pine_sapling_small", 26, (0.8, 1.6)), ("dry_branches_medium_01", 30, (0.8, 1.4)), ("rock_moss_set_02", 14, (0.7, 1.4)),
                             ("tree_stump_02", 8, (0.8, 1.2))):
        for _ in range(many):
            x = rng.uniform(BRIDGE[1] + 12, 320)
            y = track_middle(x) + rng.choice([-1, 1]) * rng.uniform(4.5, 24.0)
            put(ph(what), x, y, scale=rng.uniform(*size), sink=0.06)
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
        "wet_stone": sm("wet_stone", "Bricks100", base=(0.36, 0.4, 0.31, 1), roughness=0.45),
        "dressed": sm("dressed_stone", "Concrete034", base=(0.8, 0.71, 0.55, 1)),
        "coping": sm("coping", "Concrete034", base=(0.8, 0.78, 0.74, 1)),
        "asphalt": sm("asphalt", "Asphalt026C"),
        "kerb": sm("kerb", "Concrete034"),
    }, out_dir)
    common.reset()
    track = build_track({"gravel": sm("gravel", "Gravel023", base=(0.42, 0.37, 0.31, 1), matte=True)}, out_dir)
    layout = {"props": [], "river": [], "river_width": 2 * BED + 1.0}
    scatter(layout, random.Random(19))
    # The river's course, downstream from the north, its water over the bed.
    y = 2400.0
    while y >= -2400.0:
        layout["river"].append(engine((river_middle(y), y, WATER)))
        y -= 8.0
    write_layout(out_dir, layout)
    print("VALLEY", len(layout["props"]), "props", len(track), "track points")


main()
