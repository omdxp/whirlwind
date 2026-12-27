# What lies and grows along the valley's river: beds of loose cobbles,
# boulders with moss on their backs, rushes standing in the shallows, long
# grass over the banks, and weed streaming in the current. Written as glb
# into the folder given last on Blender's command line, run with this
# script as its Python, the folder after the arguments' separator.
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import MeshBuilder

UP = Vector((0, 0, 1))


def ball(level):
    """A sphere's points and triangles, an icosahedron cut `level` times."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1.0)
    bm.verts.ensure_lookup_table()
    points = [v.co.copy() for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return points, faces


def stone(b, rng, at, size, level, mat, mossy=0.0, rounded=1.0, sunk=0.35):
    """A stone `size` from its middle to its far end into builder `b`, lying
    at `at` sunk by `sunk` of its height: water-worn where `rounded` is 1,
    broken flat where it's less. Its texture coordinates are ground's: how
    much moss is on it, `mossy` of it at most, and how dry it is."""
    points, faces = ball(level)
    long, wide, high = size, size * rng.uniform(0.62, 0.95), size * rng.uniform(0.4, 0.68)
    turn = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.gauss(0, 0.2), 3, "X")
    seed = Vector((rng.uniform(-99, 99), rng.uniform(-99, 99), rng.uniform(-99, 99)))
    # Flats knocked off it where it's broken.
    flats = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.uniform(0.5, 0.86))
             for _ in range(int((1.0 - rounded) * 16))]
    placed = []
    for p in points:
        q = p * (1.0 + 0.16 * noise.noise(p * 1.1 + seed) + 0.05 * noise.noise(p * 2.7 + seed))
        for n, d in flats:
            over = q.dot(n) - d
            if over > 0:
                q -= n * over * 0.94
        if rounded < 1.0:
            q += p * 0.05 * (1.0 - rounded) * (noise.noise(q * 5.0 + seed) + 0.6 * noise.noise(q * 11.0 + seed))
        q = Vector((q.x * long, q.y * wide, q.z * high))
        placed.append(Vector(at) + turn @ q + UP * high * (1.0 - 2.0 * sunk))
    s = b.add([tuple(q) for q in placed])
    dry = rng.uniform(0.25, 0.85)
    for f in faces:
        a, c, d = (placed[i] for i in f)
        up = (c - a).cross(d - a).normalized().z
        uvs = []
        for i in f:
            grown = mossy * (up * 0.8 + 0.5 * noise.noise(placed[i] / size * 1.6 + seed) + 0.1)
            uvs.append((max(0.0, min(1.0, grown)), dry))
        b.face([s + i for i in f], uvs, mat)


def stone_grounds():
    """The stones' surface and the moss that grows over it."""
    rock = common.ground_material("stone", "Rock030", base=(1.0, 1.02, 1.0, 1), roughness=0.8)
    moss = common.ground_material("moss", "Ground037", base=(0.21, 0.25, 0.16, 1), roughness=0.95)
    return rock, moss


def write(b, name, out_dir, moss=None, rules=(), ground=None, grown=False):
    if moss is not None:
        # The moss is only ever a second surface; a speck of it, underneath,
        # carries it into the file.
        s = b.add([(0, 0, -0.5), (0, 0.01, -0.5), (0.01, 0, -0.5)])
        b.face([s, s + 1, s + 2], [(1, 0), (1, 0), (1, 0)], moss)
    ob = b.build(name)
    if grown:
        # Leaves are lit much as the ground they stand on is, or a stand of
        # them seen from over it is all dark sides.
        ob.data.normals_split_custom_set_from_vertices(
            [(v.normal * 0.45 + UP).normalized() for v in ob.data.vertices])
    common.export(os.path.join(out_dir, name + ".glb"), list(rules), [ob], ground=ground)
    print("RIVERSIDE", name, len(b.faces), "faces")


MOSSED = {"stone": "moss", "moss": "moss"}
# What light comes through.
BLADES = [("grass", "blade"), ("straw", "blade"), ("rush", "blade"), ("weed", "blade")]


def cobbles(seed, out_dir):
    """A bed of loose stones three metres or so across, most of them small,
    lying round a few large ones."""
    common.reset()
    rng = random.Random(seed)
    rock, moss = stone_grounds()
    b = MeshBuilder()
    laid = []
    for size, many in ((0.3, 3), (0.17, 11), (0.095, 40), (0.055, 70)):
        for _ in range(many):
            r = size * rng.uniform(0.7, 1.25)
            for _ in range(12):
                d, a = 1.6 * math.sqrt(rng.random()) * (1.0 if size < 0.2 else 0.75), rng.uniform(0, math.tau)
                x, y = d * math.cos(a), d * math.sin(a)
                if all((x - u) ** 2 + (y - v) ** 2 > (r + t) ** 2 * 0.72 for u, v, t in laid):
                    laid.append((x, y, r))
                    stone(b, rng, (x, y, 0), r, 3 if size > 0.12 else 2, rock, mossy=0.5 if size > 0.2 else 0.1, sunk=0.34)
                    break
    write(b, "cobbles_%s" % "abc"[seed % 3], out_dir, moss, ground=MOSSED)


def boulder(seed, out_dir):
    """A boulder a metre and a half long that floods have left, smaller
    ones broken off it about its foot."""
    common.reset()
    rng = random.Random(seed)
    rock, moss = stone_grounds()
    b = MeshBuilder()
    stone(b, rng, (0, 0, 0), 0.95, 6, rock, mossy=1.0, rounded=0.35 + 0.2 * (seed % 3), sunk=0.25)
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.8, 1.25)
        stone(b, rng, (d * math.cos(a), d * math.sin(a), 0), rng.uniform(0.1, 0.3), 4, rock, mossy=0.6, rounded=0.5, sunk=0.35)
    write(b, "stones_%s" % "abc"[seed % 3], out_dir, moss, ground=MOSSED)


def blade_material(name, foot, middle, tip, roughness=0.9):
    """A leaf's colour up its length from `foot` to `tip`, streaked along
    its veins."""
    w, h = 32, 256
    rng = np.random.default_rng(5)
    t = np.linspace(0, 1, h)[:, None, None]
    foot, middle, tip = (np.array(c) for c in (foot, middle, tip))
    colour = np.where(t < 0.5, foot + (middle - foot) * t * 2, middle + (tip - middle) * (t * 2 - 1) ** 1.6)
    streak = 1.0 + 0.16 * rng.standard_normal((1, w, 1)) + 0.05 * rng.standard_normal((h // 8, w, 1)).repeat(8, axis=0)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = np.clip(colour * streak, 0, 1)
    img = bpy.data.images.new(name, w, h)
    img.pixels.foreach_set(px.ravel())
    img.file_format = "PNG"
    img.pack()
    return common.material(name, colour=img, roughness=roughness)


def blade(b, rng, root, length, width, lean, heading, mat, segments=5, twist=0.4, curl=1.0, folded=0.35):
    """A leaf of grass from `root`: up, then bending over toward `heading`
    by `lean` radians at its tip, folded a little along its middle, both
    its sides faces of their own."""
    along = Vector((math.cos(heading), math.sin(heading), 0))
    side = UP.cross(along)
    p = Vector(root)
    left, mid, right = [], [], []
    turned = rng.uniform(-twist, twist)
    for k in range(segments + 1):
        t = k / segments
        bend = lean * t ** (1.0 + 0.6 * curl)
        up = UP * math.cos(bend) + along * math.sin(bend)
        if k:
            p = p + up * (length / segments)
        w = width * (1.0 - t ** 2.2) * (0.75 + 0.25 * min(1.0, t * 4)) + 0.0004
        across = Matrix.Rotation(turned * t, 3, up) @ side
        out = across.cross(up)
        left.append(tuple(p - across * w + out * w * folded))
        mid.append(tuple(p))
        right.append(tuple(p + across * w + out * w * folded))
    s = b.add(left + mid + right)
    n = segments + 1
    for k in range(segments):
        v0, v1 = k / segments, (k + 1) / segments
        for a, u0, u1 in ((0, 0.02, 0.5), (n, 0.5, 0.98)):
            i, j = s + a + k, s + a + n + k
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            b.face([i, j, j + 1, i + 1], uv, mat)
            b.face([i + 1, j + 1, j, i], uv[::-1], mat)


def rushes(seed, out_dir):
    """A stand of rushes and bulrushes, taller in its middle."""
    common.reset()
    rng = random.Random(seed)
    leaf = blade_material("rush", (0.26, 0.24, 0.12), (0.26, 0.35, 0.13), (0.55, 0.49, 0.28))
    head = common.material("bulrush", base=(0.075, 0.036, 0.016, 1), roughness=0.95)
    b = MeshBuilder()
    for _ in range(64):
        d, a = 0.5 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        tall = rng.uniform(0.75, 1.55) * (1.15 - 0.5 * d)
        blade(b, rng, (d * math.cos(a), d * math.sin(a), -0.15), tall, rng.uniform(0.006, 0.011), rng.uniform(0.1, 0.9),
              a + rng.gauss(0, 0.9), leaf, segments=6)
    for _ in range(7):
        d, a = 0.4 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        x, y, tall = d * math.cos(a), d * math.sin(a), rng.uniform(1.2, 1.65)
        tip = Vector((rng.gauss(0, 0.05), rng.gauss(0, 0.05), 1)).normalized()
        common.cylinder(b, (x, y, -0.15), tall, 0.004, leaf, sides=5, axis=tip)
        common.cylinder(b, tuple(Vector((x, y, -0.15)) + tip * tall), 0.15, 0.012, head, sides=8, axis=tip)
        common.cylinder(b, tuple(Vector((x, y, -0.15)) + tip * (tall + 0.15)), 0.07, 0.003, leaf, sides=4, axis=tip)
    write(b, "rushes_%s" % "ab"[seed % 2], out_dir, rules=[("bulrush", "opaque")] + BLADES, grown=True)


def long_grass(seed, out_dir):
    """A drift of long meadow grass gone partly to seed, over two metres
    across, thinning out at its edge."""
    common.reset()
    rng = random.Random(seed)
    green = blade_material("long_grass", (0.16, 0.2, 0.08), (0.27, 0.35, 0.12), (0.45, 0.46, 0.23))
    straw = blade_material("straw", (0.3, 0.28, 0.15), (0.52, 0.46, 0.28), (0.66, 0.58, 0.39))
    b = MeshBuilder()
    for tuft in range(34):
        d, a = 1.15 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        cx, cy = d * math.cos(a), d * math.sin(a)
        tall = rng.uniform(0.3, 0.62) * (1.1 - 0.42 * d)
        for _ in range(17):
            dry = rng.random() < 0.2
            blade(b, rng, (cx + rng.gauss(0, 0.045), cy + rng.gauss(0, 0.045), -0.04), tall * rng.uniform(0.55, 1.25),
                  rng.uniform(0.003, 0.0055), rng.uniform(0.35, 1.7), rng.uniform(0, math.tau), straw if dry else green, segments=4)
    for _ in range(26):
        # Seed heads: a stem with a few short husks up its end.
        d, a = 1.1 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        x, y, tall = d * math.cos(a), d * math.sin(a), rng.uniform(0.5, 0.85)
        heading, lean = rng.uniform(0, math.tau), rng.uniform(0.2, 0.7)
        blade(b, rng, (x, y, -0.04), tall, 0.0014, lean, heading, straw, segments=4)
        tip = Vector((x, y, -0.04)) + Vector((math.cos(heading) * math.sin(lean * 0.45), math.sin(heading) * math.sin(lean * 0.45),
                                             math.cos(lean * 0.45))) * tall
        for k in range(9):
            blade(b, rng, tuple(tip - UP * (0.012 * k)), 0.035, 0.0035, rng.uniform(0.3, 0.9), rng.uniform(0, math.tau), straw, segments=2)
    write(b, "long_grass_%s" % "ab"[seed % 2], out_dir, rules=BLADES, grown=True)


def weed(seed, out_dir):
    """Water weed rooted among stones, long ribbons of it streaming down
    the river (toward -y) and lifting as they go."""
    common.reset()
    rng = random.Random(seed)
    leaf = blade_material("weed", (0.13, 0.19, 0.06), (0.2, 0.33, 0.09), (0.36, 0.46, 0.14), roughness=0.35)
    b = MeshBuilder()
    for _ in range(46):
        x, y = rng.gauss(0, 0.16), rng.gauss(0, 0.1)
        blade(b, rng, (x, y, -0.03), rng.uniform(0.5, 1.35), rng.uniform(0.005, 0.012), rng.uniform(1.25, 1.6),
              -math.pi / 2 + rng.gauss(0, 0.2), leaf, segments=9, twist=2.4, curl=-0.9, folded=0.15)
    write(b, "weed_%s" % "ab"[seed % 2], out_dir, rules=BLADES, grown=True)


def main():
    out_dir = sys.argv[-1]
    for k in range(3):
        cobbles(30 + k, out_dir)
        boulder(60 + k, out_dir)
    for k in range(2):
        rushes(10 + k, out_dir)
        long_grass(20 + k, out_dir)
        weed(40 + k, out_dir)


main()
