# Builds the land round the old town `ww valley` shows, from ambientCG's
# CC0 surfaces: the valley floor rising into hills, a river winding across
# it east of town in a channel of gravel and earth, a stone arch bridge
# carrying the road over it, the road running on as a gravel track into a
# forest. Writes land.glb, bridge.glb and track.glb into the folder given,
# and valley.toml there placing the forest (Poly Haven's CC0 scanned
# pines, ferns, shrubs, grass, rocks and fallen wood beside the trees
# scripts/blender/trees.py grows) and the river's course. Run it as
# `blender -b --python scripts/blender/valley.py -- OUTDIR`. Then
# scripts/blender/settle.py seats all it places on what was built.
#
# Blender's z is up; the engine's y is, so a point (x, y, z) here is
# (x, z, -y) there.
import bpy
import functools
import math
import numpy as np
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alps
import common
import farmland
import polyhaven
import streets
from common import MeshBuilder, box
from terrain import (BANK, BED, BRIDGE, CUT_MOST, FOREST_X, LAND, QUAY, QUAY_REACH, RIVER_X, ROAD_HALF, TOWN, WATER, land_height,
                     on_quay, river_middle, river_off, worn)
from mathutils import Matrix, Vector, noise

def engine(p):
    return (round(p[0], 3), round(p[2], 3), round(-p[1], 3))


def track_middle(x):
    """The track's middle along y, past the bridge."""
    return 18.0 * math.sin((x - BRIDGE[1]) / 90.0) * min(1.0, max(0.0, (x - BRIDGE[1]) / 40.0))


# The ground's surfaces from the river's bed up to the woods, each mixing
# into the next: cobbles, stony earth, grass, and the forest's floor.
GROUNDS = ("bed", "bank", "grass", "forest")
# The meadow below the town kept clear of trees, x then y, open for what
# stands in it.
GLADE = (-32.0, 98.0, 116.0, 285.0)
# The forest floor's tint, and where it's mossed over and hidden by crowns,
# as the mountains' woods are painted, beside it.
FOREST_FLOOR = (0.26, 0.4, 0.27, 1)
WOODS_FAR = (0.17, 0.29, 0.34, 1)
# Grass's own tint, and what ground is tinted from lush to parched, as
# shaders/include/ground.glsl has it.
GRASS = (0.78, 0.75, 0.95)
LUSH, PARCHED = (0.62, 0.84, 0.95), (1.36, 1.12, 1.05)
# Where farmland's laid out: how far off the river, the town and the glade
# it starts, how high up it goes, and how steep.
FARMED_OFF, FARMED_HIGH, FARMED_STEEP = 6.0, 46.0, 0.16
# How many trees stand along its tracks.
FARM_TREES = 900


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
    dry = max(0.0, min(1.0, 0.12 + 0.62 * alps.told_at("dry", x, y) + n * 0.3))
    # The slopes keep greener, wetter and never mown.
    up = max(0.0, min(1.0, (alps.height(x, y) - 18.0) / 40.0))
    return dry * (1.0 - 0.62 * up)


# The picture of the farmland laid over the valley's own land: how far it
# reaches either side of the world's middle, in metres, how many
# pixels that is, and how many times lighter than white it may leave the
# ground, as ground.glsl has it.
LAID_REACH, LAID, LAID_LIGHTER = 656.0, 1024, 4.0


@functools.cache
def _laid():
    """That picture: how each spot's tinted, as a share of what the grass
    is by itself, and how far, from the south."""
    at = (np.arange(LAID) + 0.5) / LAID * 2 * LAID_REACH - LAID_REACH
    gx, gy = np.meshgrid(at, at)
    texel = at[1] - at[0]
    dy, dx = np.gradient(alps.blurred(alps.heights(gx, gy).astype(np.float32), 6), texel)
    h, woods, off = (between(np.array([[f(x, y) for x in at[::8]] for y in at[::8]], np.float32), *2 * (np.arange(LAID) / 8,))
                     for f in (land_height, forest_in, lambda x, y: abs(river_off(x, y))))
    share = farmed(gx, gy, h, np.hypot(dx, dy), woods, off)
    rough = ragged((LAID, LAID), 20, 5)
    own = fields_colour(farmland.Farmland(gx, gy), grass_palette(), rough, "laid")
    return (own / mean_colour("Grass004", GRASS + (1,))).astype(np.float32), share.astype(np.float32)


def farmed_at(x, y):
    """How far the valley's own land is farmed at (x, y)."""
    share = _laid()[1]
    i, j = (min(max(int((c + LAID_REACH) / (2 * LAID_REACH) * LAID), 0), LAID - 1) for c in (x, y))
    return float(share[j, i])


def laid_material(name):
    """The material carrying that picture into the land's file."""
    tint, share = _laid()
    light = np.clip(tint / LAID_LIGHTER, 0.0, 1.0)
    px = np.dstack([np.where(light <= 0.0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - 0.055), share]).astype(np.float32)
    im = bpy.data.images.new(name, LAID, LAID, alpha=True)
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(px.ravel())
    im.file_format = "PNG"
    im.pack()
    return common.material(name, colour=im, alpha=True)


def grass_palette():
    """The colour of grass from lush to parched, in fourths."""
    return np.array([mean_colour("Grass004", grass_tint(k / 4)) for k in range(5)], np.float32)


def farmed(x, y, h, steep, woods, off):
    """How far the ground at (x, y) is farmed, 0 to 1: `h` high and
    `steep`, `woods` metres inside the forest and `off` the river's
    middle."""
    def beyond(box, wide):
        out = np.maximum(np.maximum(box[0] - x, x - box[1]), np.maximum(box[2] - y, y - box[3]))
        return smooth(FARMED_OFF, FARMED_OFF + wide, out)
    share = beyond((TOWN[0] - 40.0, TOWN[1], TOWN[2], TOWN[3]), 14.0) * beyond(GLADE, 30.0)
    share = share * smooth(BANK + FARMED_OFF, BANK + FARMED_OFF + 9.0, off) * (1 - smooth(-14.0, -5.0, woods))
    return share * (1 - smooth(FARMED_STEEP * 0.7, FARMED_STEEP * 1.3, steep)) * (1 - smooth(FARMED_HIGH * 0.7, FARMED_HIGH, h)) * smooth(WATER + 1.8, WATER + 2.6, h)


def forest_in(x, y):
    """How far inside the forest's edge (x, y) is, in metres, below 0 in
    the open: along the river's far bank and up from it, its other sides
    wandering, with clearings in it, and wherever else the survey's
    photographs have woods."""
    def wander(size, seed):
        return noise.noise(Vector((x / size, y / size, seed)))
    by_river = x - FOREST_X - 34 * wander(60.0, 5.0) - 9 * wander(14.0, 2.0)
    broad = wander(150.0, 21.0)
    out = math.hypot((x - 250.0) / 210.0, (y - 30.0) / (330.0 if y > 30.0 else 370.0))
    forest = min(by_river, (1.0 - out) * 210.0 + 125.0 * broad + 30.0 * wander(48.0, 22.0) + 8.0 * wander(13.0, 23.0))
    # The clearings lie back from the river and the track.
    clear = 0.24 - wander(85.0, 24.0) - 0.25 * wander(30.0, 25.0)
    back = min((x - FOREST_X - 45.0) / 40.0, (abs(y - track_middle(x)) - 40.0) / 40.0) if x < 440 else 1.0
    if back > 0.0:
        forest = min(forest, clear * 90.0 + (1.0 - min(back, 1.0)) * 120.0)
    if x < FOREST_X or forest > 0.0:
        return forest if x > FOREST_X else min(forest, by_river)
    return max(forest, (alps.told_at("woods", x, y) - 0.5) * 24.0)


def grass_tint(dry):
    """The colour grass `dry` this much is tinted."""
    return tuple(g * (p + (q - p) * dry) for g, p, q in zip(GRASS, LUSH, PARCHED)) + (1.0,)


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
    # A cut right through a corner leaves it there twice, and a face with a
    # corner twice isn't drawn.
    return [[p for i, p in enumerate(part) if math.dist(p[:2], part[i - 1][:2]) > 1e-4] for part in (above, below)]


def by_the_river(x, y):
    """How far (x, y) is from the river's middle, below 0 toward the town."""
    return river_off(x, y)


def ground_at(x, y, z):
    """What the ground at (x, y), `z` high, is: 0 cobbles, 1 earth, 2 grass
    and 3 the forest's floor, and between those how far one has given way
    to the next."""
    off = by_the_river(x, y)
    # Under the quay's paving and the water by its wall.
    if -QUAY - 5.0 < off < 0 and abs(y) < QUAY_REACH + 3:
        return 0.0
    broken = noise.noise(Vector((x / 5.0, y / 5.0, 3.0))) + 0.6 * noise.noise(Vector((x / 1.7, y / 1.7, 7.0)))
    wide = noise.noise(Vector((x / 23.0, y / 23.0, 1.0)))
    if abs(off) < BANK + 30:
        # By how high over the water it lies: cobbles as far as floods wash
        # it, then a strip of bare earth, then grass.
        over = z - WATER
        cobbles = (over - 0.42 - 0.3 * broken - 0.35 * wide) / 0.35
        grass = (over - 1.15 - 0.55 * broken - 0.5 * wide) / 0.55
        low = max(0.0, min(1.0, cobbles)) + max(0.0, min(1.0, grass))
        if low < 2.0:
            return low
    # Worn earth here and there in the open, and woods past their edge.
    # Grass and moss carry on under the first trees, the bare floor coming
    # in patches and closing over only deep in.
    woods = max(0.0, min(1.0, 0.1 + (forest_in(x, y) - 10.0) / 60.0 + 0.55 * broken + 0.35 * wide))
    woods *= max(0.0, min(1.0, (abs(off) - BANK - 2.0) / 8.0))
    if woods > 0.0:
        return 2.0 + woods
    worn = max(0.0, wide + 0.35 * broken - 0.62) * (1.0 - farmed_at(x, y))
    return 2.0 - min(0.75, worn * 2.6)


def dry_at(x, y, z, ground):
    """How dry the ground there lies: 1 parched, 0 lush, down to -1 soaked
    at the water's edge and under it."""
    over = z - WATER
    if abs(by_the_river(x, y)) < BANK + 30 and over < 0.7:
        splashed = 0.28 + 0.12 * noise.noise(Vector((x / 2.0, y / 2.0, 5.0)))
        return max(-1.0, min(0.42, (over - splashed) * 5.0))
    dry = dryness(x, y)
    if ground > 2.0:
        dry += (1.0 - depth_in_woods(x, y) - dry) * (ground - 2.0)
    return dry


def build_land(m, out_dir):
    b = MeshBuilder()
    x0, x1, y0, y1 = LAND
    step = 3.0
    nx = int((x1 - x0) / step)
    ny = int((y1 - y0) / step)
    town = streets.Town(QUAY_REACH)
    # Each square of the ground is one piece, or, along the river where
    # it's seen up close, five by five.
    FINE = 5

    def is_fine(i, j):
        x, y = x0 + (i + 0.5) * step, y0 + (j + 0.5) * step
        return abs(by_the_river(x, y)) < BANK + 9 and abs(y) < 330

    def unpaved(px, py):
        return town.paved((px, py)) if town.near(px, py) else 1.0

    def tucked(px, py):
        """The same, but running in under raised paving: the land's cut in
        far longer pieces than the paving's edge curves in, and would
        leave gaps inside its bends."""
        _, off, near, what = town.fields((px, py))
        raised = what != "street" or near[1] is None or near[1].pave > 0
        return off + (1.35 if raised else 0.3)

    # Heights: the land's own at the corners, and between them, where it's
    # fine, its own too with the lumps and hollows of a worn bank, meeting
    # the plain squares beside it along straight edges.
    corner = {}

    def coarse(i, j):
        if (i, j) not in corner:
            x, y = x0 + i * step, y0 + j * step
            corner[(i, j)] = land_height(x, y) - under_crag(x, y)
        return corner[(i, j)]
    spots = {}

    def spot(k, l):
        """The vertex at fine step (k, l), made the first time it's asked
        for."""
        if (k, l) in spots:
            return spots[(k, l)]
        x, y = x0 + k * step / FINE, y0 + l * step / FINE
        i, j = min(k // FINE, nx - 1), min(l // FINE, ny - 1)
        fx, fy = k / FINE - i, l / FINE - j
        even = ((coarse(i, j) * (1 - fx) + coarse(i + 1, j) * fx) * (1 - fy) +
                (coarse(i, j + 1) * (1 - fx) + coarse(i + 1, j + 1) * fx) * fy)
        on_edge = k % FINE == 0 or l % FINE == 0
        beside = [(i, j)]
        if k % FINE == 0:
            beside.append((i - 1, j))
        if l % FINE == 0:
            beside += [(p, j - 1) for p, _ in list(beside)]
        z = even
        if (not on_edge or all(is_fine(*q) for q in beside)) and unpaved(x, y) > 0:
            z = worn(x, y)
        spots[(k, l)] = b.add([(x, y, z)])
        return spots[(k, l)]

    def face(corners):
        """A piece of ground over `corners`, vertex indices, split along
        where one surface has wholly given way to the next so each piece
        mixes only two."""
        if all(crag_at(*b.verts[c][:2]) > CRAG_FROM + 0.25 for c in corners):
            return
        kinds = [ground_at(*b.verts[c]) for c in corners]
        if min(kinds) >= 3.0:
            b.face(corners, [common.ground_uv(0.0, dry_at(*b.verts[c], 3.0)) for c in corners], m[GROUNDS[3]])
            return
        for lo in range(int(min(kinds)), max(int(math.ceil(max(kinds))), int(min(kinds)) + 1)):
            lo = min(lo, 2)
            poly = [(b.verts[c], g) for c, g in zip(corners, kinds)]
            for edge, sign in ((lo, 1), (lo + 1, -1)):
                kept = []
                for q in range(len(poly)):
                    (p, f), (r, h) = poly[q], poly[(q + 1) % len(poly)]
                    a, c = (f - edge) * sign, (h - edge) * sign
                    if a >= 0:
                        kept.append((p, f))
                    if (a > 0 and c < 0) or (a < 0 and c > 0):
                        t = a / (a - c)
                        kept.append((tuple(u + (v - u) * t for u, v in zip(p, r)), float(edge)))
                poly = kept
            if len(poly) < 3:
                continue
            whole = len(poly) == len(corners) and all(p[0] == b.verts[c] for p, c in zip(poly, corners))
            idx = corners if whole else [b.add([p]) for p, _ in poly]
            uvs = [common.ground_uv(g - lo, dry_at(*p, g)) for p, g in poly]
            b.face(idx, uvs, m[GROUNDS[lo]])

    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * step, y0 + j * step
            k, l = i * FINE, j * FINE
            if town.near(x + step / 2, y + step / 2):
                # What the town paves is its own ground.
                square = [(x, y), (x + step, y), (x + step, y + step), (x, y + step)]
                left = cut(square, tucked)[0]
                if len(left) < 3:
                    continue
                if left != square:
                    def on(px, py):
                        fx, fy = (px - x) / step, (py - y) / step
                        return ((coarse(i, j) * (1 - fx) + coarse(i + 1, j) * fx) * (1 - fy) +
                                (coarse(i, j + 1) * (1 - fx) + coarse(i + 1, j + 1) * fx) * fy)
                    # Lower where it runs in under, so it can't come through.
                    face([b.add([(px, py, on(px, py) - (0.0 if (px, py) in square else 0.08))]) for px, py in left])
                    continue
            if not is_fine(i, j):
                # A plain square, but with its edges cut wherever a fine one
                # beside it has points, so no gap opens between them.
                ring = []
                for (c, d), (e, f), (p, q) in (((0, 0), (1, 0), (i, j - 1)), ((FINE, 0), (0, 1), (i + 1, j)),
                                               ((FINE, FINE), (-1, 0), (i, j + 1)), ((0, FINE), (0, -1), (i - 1, j))):
                    pieces = FINE if 0 <= p < nx and 0 <= q < ny and is_fine(p, q) else 1
                    ring += [spot(k + c + e * n, l + d + f * n) for n in range(pieces)]
                face(ring)
                continue
            for q in range(FINE):
                for p in range(FINE):
                    face([spot(k + p, l + q), spot(k + p + 1, l + q), spot(k + p + 1, l + q + 1), spot(k + p, l + q + 1)])

    # Round its edge it runs on out and down into the wider land's own
    # surface, which is cut coarser and would leave a slit between them.
    APRON = 5.0
    hem = {}

    def edge(i, j):
        if 0 <= i <= nx and 0 <= j <= ny:
            return spot(i * FINE, j * FINE)
        if (i, j) not in hem:
            x = x0 + min(max(i, 0), nx) * step + (APRON if i > nx else -APRON if i < 0 else 0.0)
            y = y0 + min(max(j, 0), ny) * step + (APRON if j > ny else -APRON if j < 0 else 0.0)
            hem[(i, j)] = b.add([(x, y, land_height(x, y) - under_crag(x, y) - 0.8)])
        return hem[(i, j)]
    for j in range(-1, ny + 1):
        for i in range(-1, nx + 1) if j in (-1, ny) else (-1, nx):
            face([edge(i, j), edge(i + 1, j), edge(i + 1, j + 1), edge(i, j + 1)])
    # What's laid over it comes along on a speck deep under it.
    laid = laid_material("strips")
    speck = b.add([(0.0, 0.0, -90.0), (0.1, 0.0, -90.0), (0.0, 0.1, -90.0)])
    b.face([speck, speck + 1, speck + 2], [(0, 0), (1, 0), (0, 1)], laid)
    ob = b.build("land")
    # Lit by the slope of the ground round each point, not of its own piece.
    normals = []
    for v in ob.data.vertices:
        x, y = v.co.x, v.co.y
        i, j = min(max(int((x - x0) / step), 0), nx - 1), min(max(int((y - y0) / step), 0), ny - 1)
        if is_fine(i, j) and unpaved(x, y) > 0:
            e = step / FINE
            normals.append(Vector((worn(x - e, y) - worn(x + e, y), worn(x, y - e) - worn(x, y + e), 2 * e)).normalized())
            continue
        fx, fy = min(max((x - x0) / step - i, 0.0), 1.0), min(max((y - y0) / step - j, 0.0), 1.0)
        n = Vector((0, 0, 0))
        for di, dj, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            gi, gj = i + di, j + dj
            west, east = coarse(max(gi - 1, 0), gj), coarse(min(gi + 1, nx), gj)
            south, north = coarse(gi, max(gj - 1, 0)), coarse(gi, min(gj + 1, ny))
            n += k * Vector((west - east, south - north, 2 * step)).normalized()
        normals.append(n.normalized())
    ob.data.normals_split_custom_set_from_vertices(normals)
    print("LAND", len(b.faces), "faces")
    common.export(os.path.join(out_dir, "land.glb"), [], [ob], ground=dict(zip(GROUNDS, GROUNDS[1:] + GROUNDS[-1:])),
                  laid={kind: ("strips", LAID_REACH) for kind in GROUNDS[1:]})


# The bridge's three openings between its end walls and the two piers
# standing in the river, where their arches spring from, and how high each
# rises over that.
ARCHES = ((BRIDGE[0] + 3.06, RIVER_X - 8.0, 1.85), (RIVER_X - 5.5, RIVER_X + 5.5, 2.3), (RIVER_X + 8.0, BRIDGE[1] - 3.0, 1.85))
PIERS = ((RIVER_X - 8.0, RIVER_X - 5.5), (RIVER_X + 5.5, RIVER_X + 8.0))
SPRING = -3.6
# Up to here the river keeps its stone dark and wet.
WET = -3.92


# The mountains round the land, west to east and south to north: near, on
# a grid fine enough to see their gullies by, and beyond, coarser. Their
# picture is cut into squares so wide, each a texture of its own, as a mesh
# of the engine's keeps no more than `SQUARE` of one.
NEAR = (-2160.0, 2160.0, -3240.0, 3240.0)
NEAR_STEP, NEAR_WIDE = 6.0, 1080.0
FAR = (-3564.0, 3564.0, -11880.0, 4752.0)
FAR_STEP, FAR_WIDE = 18.0, 2376.0
SQUARE = 1024
# Pixels of it round each square that belong to its neighbours, so no line
# shows where two meet.
MARGIN = 6


def outside(x, y):
    """How far (x, y) is outside the valley, in metres."""
    return math.hypot(max(0.0, max(LAND[0] - x, x - LAND[1])), max(0.0, max(LAND[2] - y, y - LAND[3])))


# How much of a cliff ground is, 0 to 1, for the mountains' rock to be what
# shows there and not the valley's turf, how far under it that lies then,
# and the grid it's told on.
CRAG_FROM = 0.4
CRAG_OVER = 16.0
CRAG_STEP = 6.0


@functools.lru_cache(None)
def crags():
    xs = np.arange(LAND[0] - 60, LAND[1] + 60, CRAG_STEP)
    ys = np.arange(LAND[2] - 60, LAND[3] + 60, CRAG_STEP)
    h = np.array([[land_height(float(x), float(y)) for x in xs] for y in ys])
    down, along = np.gradient(alps.blurred(h, 1), CRAG_STEP)
    cliff = smooth(0.72, 1.0, np.hypot(down, along))
    # The river's own banks are turf and stones.
    off = np.array([[abs(river_off(float(x), float(y))) for x in xs] for y in ys])
    return xs, ys, alps.blurred(cliff * smooth(BANK + 40, BANK + 70, off), 1)


def crag_at(x, y):
    """How much of a cliff the ground at (x, y) is, numbers or arrays."""
    xs, ys, cliff = crags()
    i = np.clip((np.asarray(x) - xs[0]) / CRAG_STEP, 0, len(xs) - 1.01)
    j = np.clip((np.asarray(y) - ys[0]) / CRAG_STEP, 0, len(ys) - 1.01)
    a, b = i.astype(int), j.astype(int)
    f, g = i - a, j - b
    return ((cliff[b, a] * (1 - f) + cliff[b, a + 1] * f) * (1 - g) +
            (cliff[b + 1, a] * (1 - f) + cliff[b + 1, a + 1] * f) * g)


def under_crag(x, y):
    """How far the valley's turf is let in under a cliff's own rock there."""
    return CRAG_OVER * float(smooth(CRAG_FROM, CRAG_FROM + 0.25, crag_at(x, y)))


def mountain_height(x, y):
    """The mountains ringing the valley, as `terrain.py` has all its land."""
    return land_height(x, y)


def smooth(lo, hi, v):
    t = np.clip((v - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ragged(shape, cells, seed, octaves=4):
    """Noise about 0 over a grid of `shape`, a lump every `cells` of it at
    its broadest, each octave twice as fine and half as strong."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    strength = 1.0
    for _ in range(octaves):
        cells = max(cells, 2)
        coarse = rng.standard_normal((shape[0] // cells + 3, shape[1] // cells + 3)).astype(np.float32)
        out += strength * between(coarse, np.arange(shape[0]) / cells, np.arange(shape[1]) / cells)
        strength *= 0.55
        cells //= 2
    return out


def between(grid, i, j):
    """`grid` read along rows `i` and columns `j`, straight between its
    points."""
    i0, j0 = np.minimum(i.astype(int), grid.shape[0] - 2), np.minimum(j.astype(int), grid.shape[1] - 2)
    fi, fj = (i - i0).astype(np.float32), (j - j0).astype(np.float32)
    if grid.ndim == 3:
        fi, fj = fi[:, None, None], fj[None, :, None]
    else:
        fi, fj = fi[:, None], fj[None, :]
    a, b = grid[i0], grid[i0 + 1]
    rows = a * (1 - fi) + b * fi
    return rows[:, j0] * (1 - fj) + rows[:, j0 + 1] * fj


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


# Where the survey's ground is told from ours, and the river's bank from
# both: a value every so many metres is plenty.
FIELD = 12.0


class Fields:
    """What `terrain.py` and this script say of the ground, over all the
    mountains, read a square at a time."""

    def __init__(self):
        xs = np.arange(alps.REACH[0], alps.REACH[1] + FIELD, FIELD)
        ys = np.arange(alps.REACH[2], alps.REACH[3] + FIELD, FIELD)
        shape = (len(ys), len(xs))
        self.away, self.wood, self.dry, self.river = (np.full(shape, 1e4, np.float32) for _ in range(4))
        for j, y in enumerate(ys):
            middle = river_middle(y)
            for i, x in enumerate(xs):
                if abs(x - middle) < 160 and y > -2900:
                    self.river[j, i] = abs(river_off(x, y))
                away = outside(x, y)
                self.away[j, i] = away or -min(x - LAND[0], LAND[1] - x, y - LAND[2], LAND[3] - y)
                if away < 420:
                    self.wood[j, i], self.dry[j, i] = forest_in(x, y), dryness(x, y)

    def read(self, grid, xs, ys):
        return between(grid, (ys - alps.REACH[2]) / FIELD, (xs - alps.REACH[0]) / FIELD)


def square_maps(name, x0, y0, wide, grid_step, fields, picture, broad, palette):
    """The colour and relief of the square `wide` across from (`x0`, `y0`):
    the survey's photograph, turning into the valley's own ground beside it,
    with the river's banks, and snow where it's high and not steep; and the
    relief too fine for a grid of `grid_step`."""
    texel = wide / (SQUARE - 2 * MARGIN)
    # A row and a column more, for the relief's slopes.
    at = (np.arange(SQUARE) + 0.5 - MARGIN) * texel
    xs, ys = x0 + at, y0 + at
    gx, gy = np.meshgrid(xs, ys)
    h = alps.heights(gx, gy).astype(np.float32)
    colour, soft = (between(p, np.clip((ys - alps.REACH[2]) / alps.SHOT, 0, picture.shape[0] - 1.01),
                     np.clip((xs - alps.REACH[0]) / alps.SHOT, 0, picture.shape[1] - 1.01)).astype(np.float32) for p in (picture, broad))
    away, wood, dry, wet = (fields.read(g, xs, ys) for g in (fields.away, fields.wood, fields.dry, fields.river))
    rough = ragged((SQUARE, SQUARE), int(64 / texel), zlib.crc32(name.encode()))
    dhy, dhx = np.gradient(h, texel)
    slope = np.hypot(dhx, dhy)
    # The colours a clear day's haze took from the photographs.
    grey = colour.mean(axis=2, keepdims=True)
    colour = np.clip(grey + (colour - grey) * 0.98, 0.0, 1.0) * np.array([0.97, 0.9, 0.86], np.float32)
    # Ours, beside the land.
    d = np.clip(dry * 4, 0, 3.999)
    k = d.astype(int)
    f = (d - k)[..., None]
    grass = palette["grass"][k] * (1 - f) + palette["grass"][k + 1] * f
    grass = grass + (palette["floor"] - grass) * smooth(-14, 14, wood)[..., None]
    colour = grass + (colour - grass) * smooth(6.0, 110.0, away + 22 * rough)[..., None]
    bank = palette["bank"] * (1 + 0.12 * rough)[..., None]
    colour = colour + (bank - colour) * (1 - smooth(BED + 4, BED + 9, wet + 2.5 * rough))[..., None]
    # The plain's farmed, strip by strip; what stood there in the
    # photographs only tells in it.
    calm = max(int(8 / texel), 1)
    cy, cx = np.gradient(alps.blurred(h, calm), texel)
    share = farmed(gx, gy, h, np.hypot(cx, cy), np.where(wood < 1e3, wood, -1e3), wet)
    told_woods = between(alps.told()[1], np.clip((ys - alps.REACH[2]) / alps.told()[2], 0, alps.told()[1].shape[0] - 1.01),
                         np.clip((xs - alps.REACH[0]) / alps.told()[2], 0, alps.told()[1].shape[1] - 1.01))
    share = (share * (1 - smooth(0.25, 0.6, told_woods)))[..., None].astype(np.float32)
    if share.max() > 0:
        strips = fields_colour(farmland.Farmland(gx, gy), palette["grass"], rough, name)
        light = colour.mean(axis=2, keepdims=True)
        grain = np.clip(light / (alps.blurred(light[..., 0], max(int(9 / texel), 1))[..., None] + 0.005), 0.8, 1.25)
        colour = colour + (strips * (0.5 + 0.5 * grain) - colour) * share
    snow = smooth(980, 1330, h + 90 * rough) * (1 - smooth(0.75, 1.35, slope + 0.2 * rough))
    colour = colour + (np.array([0.78, 0.81, 0.87], np.float32) - colour) * snow[..., None]
    # A picture from above smears down a cliff: there only its broad colour,
    # for the shader to lay rock from the side in.
    cliff = smooth(0.65, 1.15, slope)[..., None]
    colour = colour + (soft * 0.9 - colour) * cliff * (1 - snow[..., None])
    encoded = np.where(colour <= 0.0031308, colour * 12.92, 1.055 * np.clip(colour, 0, 1) ** (1 / 2.4) - 0.055)
    # What the mesh's grid can't hold of the heights, and crowns and tufts by
    # how light the photograph has them.
    pad = int(math.ceil(grid_step / texel))
    fine = h - alps.blurred(h, max(pad // 2, 1))
    light = colour.mean(axis=2)
    crowns = (light - alps.blurred(light, 3)) / (alps.blurred(light, 3) + 0.01)
    fine = fine + 0.9 * np.clip(crowns, -0.7, 0.9) * (1 - snow) * (1 - cliff[..., 0])
    ry, rx = np.gradient(fine.astype(np.float32), texel)
    up = 1 / np.sqrt(rx * rx + ry * ry + 1)
    relief = np.dstack([-rx * up, -ry * up, up]) * 0.5 + 0.5
    return painted(name + "_colour", encoded, True), painted(name + "_relief", relief, False)


def fields_colour(farm, grass, rough, name):
    """The colour of the strips of `farm`, `grass` its from lush to parched,
    broken up by `rough` and by tufts drawn from `name`."""
    def grown(dry):
        d = np.clip(dry * 4, 0, 3.999)
        k = d.astype(int)
        f = (d - k)[..., None]
        return grass[k] * (1 - f) + grass[k + 1] * f
    own = grown(farm.dry()) * farm.light()[..., None]
    rim = np.clip((farm.edge - 0.4) / 1.6, 0.0, 1.0)[..., None]
    middle = grass[2].mean()
    for kind, tint, how in ((farmland.CORN, (1.55, 1.16, 0.5), 0.75), (farmland.PLOUGHED, (0.95, 0.72, 0.5), 0.85), (farmland.HAY, (1.65, 1.38, 0.72), 0.5)):
        own = np.where((farm.kind == kind)[..., None], own + (np.array(tint) * middle * farm.light()[..., None] - own) * how * rim, own)
    own = own + (np.array((1.7, 1.52, 1.2)) * middle - own) * 0.8 * farm.track()[..., None]
    tufts = np.random.default_rng(zlib.crc32(name.encode()) + 1).random(rough.shape, np.float32)
    return (own * (1 + 0.1 * rough + 0.13 * (alps.blurred(tufts, 1) - 0.5))[..., None]).astype(np.float32)


def build_mountains(out_dir):
    fields = Fields()
    picture = alps.picture()
    broad = np.dstack([alps.blurred(picture[..., k], 12) for k in range(3)]).astype(np.float16)
    palette = {"grass": grass_palette(),
               "floor": mean_colour("Ground078", WOODS_FAR), "bank": mean_colour("Ground106")}
    verts, faces, uvs, slots, mats = [], [], [], [], []
    count = 0

    def tall(xs, ys):
        """The land's heights over a grid, ours where the river runs or the
        land's edge is near, the survey's elsewhere, much quicker."""
        gx, gy = np.meshgrid(xs, ys)
        h = alps.heights(gx, gy) - 0.02
        for j, y in enumerate(ys):
            middle = river_middle(y)
            # As far as its channel's sides reach into higher ground.
            near = (np.abs(xs - middle) < 1.5 * (BANK + CUT_MOST) + 8) | ((xs > LAND[0] - 560) & (xs < LAND[1] + 200) & (LAND[2] - 200 < y < LAND[3] + 200))
            for i in np.nonzero(near)[0]:
                x = float(xs[i])
                h[j, i] = land_height(x, float(y))
                if outside(x, y) == 0.0:
                    # Under the valley's land a little way in from its edge,
                    # so no gap shows between them.
                    edge = min(x - LAND[0], LAND[1] - x, y - LAND[2], LAND[3] - y)
                    # Where the ground's a cliff they come out over it.
                    h[j, i] -= (0.4 + min(edge, 60.0) * 0.12) * (1 - float(smooth(CRAG_FROM - 0.15, CRAG_FROM, crag_at(x, float(y)))))
        return h

    def lay(kind, reach, step, wide, hole, grid):
        """Squares `wide` across over `reach`, all but what lies in `hole`."""
        nonlocal count
        n = int(round(wide / step))
        for q in range(int(round((reach[3] - reach[2]) / wide))):
            for p in range(int(round((reach[1] - reach[0]) / wide))):
                x0, y0 = reach[0] + p * wide, reach[2] + q * wide
                xs, ys = x0 + np.arange(n + 1) * step, y0 + np.arange(n + 1) * step
                mx, my = np.meshgrid(xs[:-1], ys[:-1])
                keep = ~((mx >= hole[0] - 0.1) & (mx + step <= hole[1] + 0.1) & (my >= hole[2] - 0.1) & (my + step <= hole[3] + 0.1))
                if wide == NEAR_WIDE:
                    keep |= crag_at(mx + step / 2, my + step / 2) > CRAG_FROM - 0.3
                if not keep.any():
                    continue
                h = grid(xs, ys)
                gx, gy = np.meshgrid(xs, ys)
                verts.append(np.stack([gx, gy, h], axis=2).reshape(-1, 3).astype(np.float32))
                j, i = np.nonzero(keep)
                a = count + j * (n + 1) + i
                faces.append(np.stack([a, a + 1, a + n + 2, a + n + 1], axis=1))
                name = "mountains_%s_%d_%d" % (kind, q, p)
                colour, relief = square_maps(name, x0, y0, wide, step, fields, picture, broad, palette)
                m = common.material(name, colour=colour, normal=relief, roughness=0.92)
                span = (SQUARE - 2 * MARGIN) / SQUARE
                u = lambda c: MARGIN / SQUARE + c / n * span
                uvs.append(np.stack([np.stack([u(i + e), u(j + f)], axis=1) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))], axis=1))
                slots.append(np.full(len(i), len(mats)))
                mats.append(m)
                count += (n + 1) ** 2
                print("SQUARE", name, len(i), flush=True)

    # The coarse grid meets the fine one along its edge, drawn straight there
    # between the coarse one's points so no gap opens.
    def near_grid(xs, ys):
        h = tall(xs, ys)
        ratio = int(FAR_STEP / NEAR_STEP)
        for side, line in ((0, xs[0] == NEAR[0]), (-1, xs[-1] == NEAR[1])):
            if line:
                k = np.arange(len(ys))
                h[:, side] = np.interp(k, k[::ratio], h[::ratio, side])
        for side, line in ((0, ys[0] == NEAR[2]), (-1, ys[-1] == NEAR[3])):
            if line:
                k = np.arange(len(xs))
                h[side, :] = np.interp(k, k[::ratio], h[side, ::ratio])
        return h
    under = 4 * NEAR_STEP
    lay("near", NEAR, NEAR_STEP, NEAR_WIDE, (LAND[0] + under, LAND[1] - under, LAND[2] + under, LAND[3] - under), near_grid)
    lay("far", FAR, FAR_STEP, FAR_WIDE, NEAR, tall)
    # The rock whose relief they're given up close, on a speck of ground far
    # under them.
    verts.append(np.array([(0, 0, -90.0), (0.1, 0, -90.0), (0.1, 0.1, -90.0), (0, 0.1, -90.0)], np.float32))
    faces.append(np.array([[count, count + 1, count + 2, count + 3]]))
    uvs.append(np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], np.float32))
    slots.append(np.array([len(mats)]))
    mats.append(common.ground_material("crag", "cliff_side"))
    v, f = np.concatenate(verts), np.concatenate(faces)
    me = bpy.data.meshes.new("mountains")
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(uvs).astype(np.float32).ravel())
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.concatenate(slots).astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new("mountains", me)
    bpy.context.scene.collection.objects.link(ob)
    print("MOUNTAINS", len(f), "faces", len(mats), "materials")
    common.export(os.path.join(out_dir, "mountains.glb"), [], [ob], crags={m.name: "crag" for m in mats[:-1]})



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
        middle = (arch[0] + arch[1]) / 2
        # The mortar they're bedded in, a little back from their faces, so
        # no light comes through a joint.
        bed, head = arch_ring(arch, -0.004), arch_ring(arch, 0.52)
        for i in range(len(bed) - 1):
            p, q, r0, r1 = bed[i], bed[i + 1], head[i], head[i + 1]
            u0, u1 = i * 0.12, (i + 1) * 0.12
            for side in (1, -1):
                y0, y1 = side * (width - 0.05), side * (width + 0.035)
                quad([(p[0], y1, p[1]), (q[0], y1, q[1]), (r1[0], y1, r1[1]), (r0[0], y1, r0[1])],
                     [(u0, 0), (u1, 0), (u1, 0.17), (u0, 0.17)], "stone", (0, side, 0))
                quad([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])],
                     [(u0, 0), (u1, 0), (u1, 0.03), (u0, 0.03)], "stone",
                     (middle - (p[0] + q[0]) / 2, 0, SPRING - 1 - (p[1] + q[1]) / 2))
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
                # Each goes some way back under the vault, and is closed there.
                back, front = side * (width - (0.42 if k % 2 else 0.27)), side * proud
                for j in (0, 1):
                    quad([(lo[j][0], front, lo[j][1]), (lo[j + 1][0], front, lo[j + 1][1]),
                          (hi[j + 1][0], front, hi[j + 1][1]), (hi[j][0], front, hi[j][1])],
                         [(u + 0.1 * j, v), (u + 0.1 + 0.1 * j, v), (u + 0.1 + 0.1 * j, v + 0.35), (u + 0.1 * j, v + 0.35)],
                         "dressed", (0, side, 0))
                    up = [(x + (x - middle) * 0.004, z + 0.03) for x, z in (lo[j], lo[j + 1])]
                    quad([(lo[j][0], back, lo[j][1]), (lo[j + 1][0], back, lo[j + 1][1]), (up[1][0], back, up[1][1]), (up[0][0], back, up[0][1])],
                         [(u, v), (u + 0.1, v), (u + 0.1, v + 0.01), (u, v + 0.01)], "dressed", (0, -side, 0))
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
    def lay(x0, y0, x1, y1, z, mat, gutter):
        """A level floor of `mat`, worn in patches and dirtier near the line
        y = `gutter` either side of the middle."""
        nx, ny = max(1, round((x1 - x0) / 0.5)), max(1, round((y1 - y0) / 0.5))
        at = [[(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]

        def used(p):
            n = 0.5 * noise.noise(Vector((p[0] / 9.0, p[1] / 5.0, 5.7))) + 0.35 * noise.noise(Vector((p[0] / 2.9, p[1] / 2.9, 2.2)))
            return common.ground_uv(max(0.0, min(1.0, 0.36 + 0.8 * n)), 0.95 * math.exp(-abs(abs(p[1]) - gutter) / 0.4))
        for j in range(ny):
            for i in range(nx):
                cell = [at[j][i], at[j][i + 1], at[j + 1][i + 1], at[j + 1][i]]
                quad([(*p, z) for p in cell], [used(p) for p in cell], mat, (0, 0, 1))

    # The deck's road, kerbs, paving, and parapets with coping stones along
    # the top.
    lay(BRIDGE[0] - 0.5, -ROAD_HALF, BRIDGE[1] + 0.5, ROAD_HALF, 0.0, "asphalt", ROAD_HALF)
    for side in (1, -1):
        ks, ps = sorted((side * ROAD_HALF, side * (ROAD_HALF + 0.3))), sorted((side * (ROAD_HALF + 0.3), side * (width - 0.45)))
        x = BRIDGE[0] - 0.5
        while x < BRIDGE[1] + 0.5:
            box(b, (x, ks[0], -0.4), (min(x + 0.985, BRIDGE[1] + 0.5), ks[1], deck), m["kerb"], 0.5)
            x += 1.0
        lay(BRIDGE[0] - 0.5, ps[0], BRIDGE[1] + 0.5, ps[1], deck, "paving", width - 0.45)
        pa, pb = sorted((side * (width - 0.45), side * width))
        box(b, (BRIDGE[0], pa, deck), (BRIDGE[1], pb, top), m["stone"], 0.33)
        ca, cb = sorted((side * (width - 0.5), side * (width + 0.05)))
        x = BRIDGE[0]
        while x < BRIDGE[1]:
            box(b, (x, ca, top), (min(x + 0.9, BRIDGE[1]), cb, top + 0.17), m["coping"], 0.6)
            x += 0.92
        for px in (BRIDGE[0], BRIDGE[1] - 0.9):
            box(b, (px, ca - 0.05, deck), (px + 0.9, cb + 0.05, deck + 1.45), m["stone"], 0.5)
    ob = b.build("bridge", smooth=False)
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


def lying(x, y, across, yaw):
    """How something `across` from its middle to its edge lies on the ground
    at (x, y), turned `yaw` degrees: along the slope there, let into it far
    enough that nothing at its edge hangs over a hollow. Where it stands and
    how it's turned about the engine's axes, x first."""
    round_it = [(across * r * math.cos(k * math.pi / 6), across * r * math.sin(k * math.pi / 6)) for r in (0.5, 0.95) for k in range(12)]
    here = worn(x, y)
    heights = [worn(x + u, y + v) for u, v in round_it]
    # The plane nearest those heights.
    spread = sum(u * u for u, _ in round_it)
    sx = sum(u * h for (u, _), h in zip(round_it, heights)) / spread
    sy = sum(v * h for (_, v), h in zip(round_it, heights)) / spread
    middle = (here + sum(heights)) / (1 + len(heights))
    under = min([here - middle] + [h - middle - u * sx - v * sy for (u, v), h in zip(round_it, heights)])
    up = Vector((-sx, 1.0, sy)).normalized()
    turn = Vector((0, 1, 0)).rotation_difference(up).to_matrix() @ Matrix.Rotation(math.radians(yaw), 3, "Y")
    return (x, y, middle + 0.7 * under), tuple(round(math.degrees(a), 2) for a in turn.to_euler("XYZ"))


# How far stones and beds of them reach from their middles, as made.
STONES_REACH = {"stones": 1.3, "cobbles": 1.6}


def scatter(layout, rng):
    """The forest past the river, and what grows along the banks and in the
    meadow between town and river."""
    def put(path, x, y, yaw=None, scale=1.0, sink=0.0):
        yaw = rng.uniform(0, 360) if yaw is None else yaw
        # Only what belongs by the river stands in it, wherever it winds.
        if not path.startswith("assets/models/valley/riverside/") and worn(x, y) < WATER + 0.8:
            return
        at, turned = (x, y, land_height(x, y) - sink), (0.0, yaw, 0.0)
        if "/stones_" in path:
            at, turned = lying(x, y, STONES_REACH["stones"] * scale, yaw)
        layout["props"].append((path, engine(at), turned, scale))

    def ph(name):
        if name not in fetched:
            fetched.add(name)
            polyhaven.fetch(name, os.path.join(common.HERE, "..", "..", "fun-out", "polyhaven"))
        return "fun-out/polyhaven/%s/%s_1k.gltf" % (name, name)

    beside = "assets/models/valley/riverside/%s.glb"

    def stand(path, x, y, scale, yaw=None):
        """Puts a model on the ground as it lies up close."""
        yaw = rng.uniform(0, 360) if yaw is None else yaw
        at, turned = (x, y, worn(x, y)), (0.0, yaw, 0.0)
        if "/cobbles_" in path:
            at, turned = lying(x, y, STONES_REACH["cobbles"] * scale, yaw)
        layout["props"].append((path, engine(at), turned, scale))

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
    while len(placed) < 5200 and tries < 160000:
        tries += 1
        x = rng.uniform(FOREST_X - 40, LAND[1] - 4)
        y = rng.uniform(LAND[2] + 4, LAND[3] - 4)
        inside = forest_in(x, y)
        if inside < 0 or rng.random() > 0.35 + inside / 30.0 or abs(river_off(x, y)) < BANK + 3:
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
    # And on up the mountains' sides past the land's edge, thinning out with
    # distance, wherever the survey's photographs have woods, so those stand
    # up off the ground from as near as they're seen.
    climbing = 0
    tries = 0
    while climbing < 9000 and tries < 120000:
        tries += 1
        x = rng.uniform(LAND[0] - 700, LAND[1] + 700)
        y = rng.uniform(LAND[2] - 900, LAND[3] + 1100)
        out = outside(x, y)
        if out < 1.0 or abs(river_off(x, y)) < BANK + 4 or rng.random() > alps.told_at("woods", x, y):
            continue
        z = mountain_height(x, y)
        slope = math.hypot(mountain_height(x + 6, y) - z, mountain_height(x, y + 6) - z) / 6
        clumps = noise.noise(Vector((x / 90.0, y / 90.0, 14.0)))
        if slope > 1.5 or rng.random() > 1.2 - out / 900.0 + 0.4 * clumps or not free(x, y, 2.4):
            continue
        cells.setdefault((int(x // 6), int(y // 6)), []).append((x, y, 2.6))
        climbing += 1
        layout["props"].append((trees % (rng.choice(["pine_a", "pine_b"]) if rng.random() < 0.95 else "beech_a"),
                                engine((x, y, z - 0.35)), (0.0, rng.uniform(0, 360), 0.0), rng.uniform(0.75, 1.25)))
    # Trees along some of the farmland's tracks, broad ones with gaps
    # between, and one here and there in the corner of a field.
    # Drawn apart from the rest, so it's left as it was.
    own = random.Random(71)
    spots = np.random.default_rng(71).uniform((-1500.0, -2500.0), (1500.0, 2300.0), (600000, 2))
    farm = farmland.Farmland(spots[:, 0], spots[:, 1])
    by_track = (np.abs(farm.off - 4.2) < 1.3) & farm.lined()
    corner = np.random.default_rng(72).random(len(spots)) < 0.0004
    lined = 0
    for x, y in spots[by_track | corner].tolist():
        if lined >= FARM_TREES:
            break
        if noise.noise(Vector((x / 40.0, y / 40.0, 33.0))) < -0.25 or alps.told_at("woods", x, y) > 0.4 or not free(x, y, 3.0):
            continue
        z = mountain_height(x, y) if outside(x, y) > 0 else land_height(x, y)
        steep = math.hypot(land_height(x + 8, y) - z, land_height(x, y + 8) - z) / 8
        if farmed(x, y, z, steep, forest_in(x, y), abs(river_off(x, y))) < 0.6:
            continue
        cells.setdefault((int(x // 6), int(y // 6)), []).append((x, y, 3.0))
        lined += 1
        layout["props"].append((trees % own.choice(["beech_a", "beech_b"]), engine((x, y, z - 0.2)), (0.0, own.uniform(0, 360), 0.0), own.uniform(0.6, 1.05)))
    print("FARM TREES", lined)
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
        put(beside % ("stones_%s" % rng.choice("abc")), x, y, scale=rng.uniform(0.5, 1.3), sink=0.1)
    # And in the stream, in twos and threes, for it to break over.
    for group in (-104, -78, -50, -31, 24, 47, 72, 101):
        for _ in range(rng.randint(2, 4)):
            y = group + rng.uniform(-4, 4)
            x = river_middle(y) + rng.uniform(1.0, BED + 1.5)
            put(beside % ("stones_%s" % rng.choice("abc")), x, y, scale=rng.uniform(1.1, 2.0), sink=-0.15)
    # Up from the bed to the turf: cobbles thick along the water and about
    # the bed, rushes where they're slack, long grass on the lip over them
    # in drifts and out into the meadow, and weed streaming in midstream.
    def drifting(x, y, size, seed):
        return noise.noise(Vector((x / size, y / size, seed)))
    for _ in range(12000):
        y = rng.uniform(-250, 250)
        off = rng.choice([-1, 1]) * rng.uniform(0, BANK + 12)
        x = river_middle(y) + off
        if on_the_quay(x, y) and off < -QUAY + 0.6 or abs(y) < 7 and x > RIVER_X - 20:
            continue
        over = worn(x, y) - WATER
        chance = rng.random()
        if over < -0.25:
            if chance < 0.13 + 0.5 * drifting(x, y, 6.0, 31.0):
                stand(beside % ("cobbles_%s" % rng.choice("abc")), x, y, rng.uniform(0.8, 1.5))
            elif chance < 0.2 and over < -0.6 and drifting(x, y, 9.0, 12.0) > 0.05:
                stand(beside % ("weed_%s" % rng.choice("ab")), x, y, rng.uniform(0.8, 1.4), yaw=rng.gauss(0, 14))
        elif over < 0.7:
            if drifting(x, y, 8.0, 5.0) > 0.12 and over < 0.35:
                if chance < 0.75:
                    stand(beside % ("rushes_%s" % rng.choice("ab")), x, y, rng.uniform(0.7, 1.15))
            elif chance < 0.5:
                stand(beside % ("cobbles_%s" % rng.choice("abc")), x, y, rng.uniform(0.6, 1.2))
        elif chance < 0.85 + 0.9 * drifting(x, y, 7.0, 8.0):
            stand(beside % ("long_grass_%s" % rng.choice("ab")), x, y, rng.uniform(0.8, 1.5))
    # What grows under the trees along the track, where it's walked past:
    # grass and ferns in drifts, nettles, saplings, moss and fallen wood.
    for _ in range(5200):
        x = rng.uniform(BRIDGE[1] + 3, 330)
        off = rng.choice([-1, 1]) * (3.1 + abs(rng.gauss(0, 13)))
        y = track_middle(x) + off
        drift = noise.noise(Vector((x / 9.0, y / 9.0, 4.0))) + 0.4 * noise.noise(Vector((x / 3.0, y / 3.0, 8.0)))
        if abs(river_off(x, y)) < BANK - 2 or drift < rng.uniform(-0.35, 0.35):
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
        tree, size, yaw = trees % rng.choice(kind), rng.uniform(0.85, 1.3), rng.uniform(0, 360)
        if not (GLADE[0] < x < GLADE[1] and GLADE[2] < y < GLADE[3]):
            put(tree, x, y, yaw, size)

    # Tall grass over the glade in drifts, thickest in its hollows.
    for _ in range(9000):
        x, y = rng.uniform(GLADE[0] - 30, GLADE[1]), rng.uniform(GLADE[2] - 4, GLADE[3] + 25)
        if abs(river_off(x, y)) < BANK + 6 or rng.random() > 0.28 + 1.3 * drifting(x, y, 17.0, 21.0) + 0.5 * drifting(x, y, 5.0, 3.0):
            continue
        stand(beside % ("long_grass_%s" % rng.choice("ab")), x, y, rng.uniform(0.7, 1.5))


def write_layout(out_dir, layout):
    lines = ["# Where `ww valley` places what scripts/blender/valley.py made.",
             'name = "valley"', "spawn = [0.0, 0.0, 0.0]", ""]
    for model, at, turned, scale in layout["props"]:
        lines += ["[[prop]]", 'model = "%s"' % model, "at = [%s, %s, %s]" % at,
                  "turn = [%s, %s, %s]" % tuple(round(a, 2) for a in turned), "scale = %s" % round(scale, 3), "solid = false", ""]
    pts = ", ".join("[%s, %s, %s]" % p for p in layout["river"])
    lines += ["[river]", "width = %s" % layout["river_width"], "course = [%s]" % pts, ""]
    open(os.path.join(out_dir, "valley.toml"), "w", newline="\n").write("\n".join(lines))


def main():
    # The folder, then, to make only some of it again, which.
    out_dir, *only = sys.argv[sys.argv.index("--") + 1:]

    def wanted(part):
        if only and part not in only:
            return False
        common.reset()
        return True
    os.makedirs(out_dir, exist_ok=True)
    sm = common.surface_material
    gm = common.ground_material
    if wanted("land"):
        build_land({
            "bed": gm("bed", "ganges_river_pebbles", base=(0.66, 0.76, 0.78, 1), roughness=0.78),
            "bank": gm("bank", "brown_mud_rocks_01", base=(0.95, 0.92, 0.85, 1), roughness=0.92),
            "grass": gm("grass", "Grass004", base=GRASS + (1,), roughness=0.93),
            "forest": gm("forest", "mud_forest", base=FOREST_FLOOR, roughness=0.95),
        }, out_dir)
    if wanted("mountains"):
        build_mountains(out_dir)
    if wanted("bridge"):
        worn = common.worn_material
        mossed = common.ground_material("mossed_plaster", "worn_mossy_plasterwall", wanted=(0.21, 0.195, 0.155), roughness=0.95)
        cracked = common.ground_material("asphalt_old", "asphalt_02", wanted=(0.115, 0.112, 0.104), roughness=0.95)
        moss = common.ground_material("paving_moss", "Ground037", wanted=(0.06, 0.068, 0.028), roughness=1.0)
        build_bridge({
            "stone": worn("stone", "Bricks100", mossed, common.PATTERNED),
            "wet_stone": sm("wet_stone", "Bricks100", base=(0.36, 0.4, 0.31, 1), roughness=0.45),
            "dressed": worn("dressed_stone", "grey_plaster_02", mossed, 0, wanted=(0.36, 0.31, 0.235)),
            "coping": worn("coping", "concrete_wall_007", mossed, 0, wanted=(0.38, 0.34, 0.28)),
            "asphalt": worn("asphalt", "asphalt_pit_lane", cracked, common.LAID, wanted=(0.068, 0.066, 0.062), roughness=0.95),
            "kerb": worn("kerb", "grey_plaster_02", mossed, 0, wanted=(0.33, 0.3, 0.255)),
            "paving": worn("paving", "pavement_02", moss, common.LAID + common.JOINTS, wanted=(0.29, 0.245, 0.19)),
        }, out_dir)
    if wanted("track"):
        build_track({"gravel": sm("gravel", "Gravel023", base=(0.42, 0.37, 0.31, 1), matte=True)}, out_dir)
    if not wanted("props"):
        return
    layout = {"props": [], "river": [], "river_width": 2 * BED + 1.0}
    scatter(layout, random.Random(19))
    # The river's course, downstream from the north, its water over the bed.
    y = 4700.0
    while y >= -2840.0:
        layout["river"].append(engine((river_middle(y), y, WATER)))
        y -= 8.0
    write_layout(out_dir, layout)
    print("VALLEY", len(layout["props"]), "props")


if __name__ == "__main__":
    main()
