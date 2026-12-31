# The trout of `ww valley`'s river: a body lofted along its spine, its fins,
# eyes, and a skin painted here (back, flank and belly, spots ringed pale,
# scales in relief), bound to a chain of bones the shoal bends as it swims.
# Run: blender -b --python scripts/blender/fish.py -- OUTDIR
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
import numpy as np
from mathutils import Vector

import common

# Nose to the end of the tail, in metres.
LENGTH = 0.44
# Where along it each bone of the spine starts, 0 at the nose.
SPINE = (0.0, 0.2, 0.32, 0.44, 0.56, 0.67, 0.77, 0.86, 0.94)
# The body's outline along it: how far over and under its axis it reaches,
# and how wide it is to a side, all in lengths.
ALONG = (0.0, 0.012, 0.04, 0.09, 0.15, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.8, 0.86, 0.9)
OVER = (0.004, 0.018, 0.034, 0.054, 0.072, 0.087, 0.1, 0.103, 0.096, 0.082, 0.063, 0.049, 0.043, 0.044)
UNDER = (0.004, 0.018, 0.034, 0.053, 0.072, 0.088, 0.103, 0.106, 0.098, 0.08, 0.057, 0.044, 0.04, 0.042)
WIDE = (0.003, 0.016, 0.03, 0.043, 0.053, 0.06, 0.066, 0.067, 0.061, 0.05, 0.035, 0.022, 0.014, 0.009)
RINGS = 56
SIDES = 28


def smooth_through(xs, ys, x):
    """The curve through the points, eased from one to the next."""
    d = np.gradient(np.array(ys), np.array(xs))
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2))
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * d[i] +
            (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * d[i + 1])


def place(t, side=0.0, up=0.0):
    """`t` along the fish, `side` out to its left and `up`, in lengths; its
    nose toward -y, which is +z in the engine."""
    return ((side) * LENGTH, (t - 0.42) * LENGTH, up * LENGTH)


def ring_point(t, a):
    over, under, wide = (smooth_through(ALONG, k, t) for k in (OVER, UNDER, WIDE))
    c, s = math.cos(a), math.sin(a)
    # A little flatter at the sides than an ellipse, keeled along the belly.
    x = math.copysign(abs(s) ** 0.92, s) * wide
    z = c * (over if c > 0 else under)
    return place(t, x, z)


def paint(rng, w=2048, h=1024):
    """The skin: its colour, and its relief as a normal map."""
    u = (np.arange(w) + 0.5) / w * 0.9
    v = (np.arange(h) + 0.5) / h
    uu, vv = np.meshgrid(u, v)
    height = np.cos(vv * 2 * np.pi)

    def mix(a, b, k):
        return a + (np.array(b) - a) * k[..., None]

    def step(lo, hi, x):
        k = np.clip((x - lo) / (hi - lo), 0, 1)
        return k * k * (3 - 2 * k)

    # Soft mottling, so no part of it is one flat colour.
    def cloudy(cells, seed):
        r = np.random.default_rng(seed)
        gh, gw = cells
        g = r.random((gh, gw))
        y = vv * gh
        x = uu / 0.9 * gw
        y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
        fy, fx = y - y0, x - x0
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a = g[y0 % gh, x0 % gw] * (1 - fx) + g[y0 % gh, (x0 + 1) % gw] * fx
        b = g[(y0 + 1) % gh, x0 % gw] * (1 - fx) + g[(y0 + 1) % gh, (x0 + 1) % gw] * fx
        return a * (1 - fy) + b * fy
    mottle = 0.6 * cloudy((14, 26), 3) + 0.4 * cloudy((40, 80), 4)
    c = np.zeros((h, w, 3)) + np.array((0.78, 0.72, 0.55))
    c = mix(c, (0.62, 0.49, 0.22), step(-0.75, -0.3, height + 0.2 * (mottle - 0.5)))
    c = mix(c, (0.40, 0.34, 0.15), step(-0.1, 0.45, height + 0.3 * (mottle - 0.5)))
    c = mix(c, (0.17, 0.17, 0.09), step(0.35, 0.85, height + 0.35 * (mottle - 0.5)))
    c *= (0.86 + 0.28 * mottle)[..., None]

    # Scales, in rows each half a scale on from the last, finer to the tail.
    rows = vv * 120
    cols = uu * 150
    row = np.floor(rows)
    off = np.where(row % 2 == 0, 0.0, 0.5)
    fx = (cols + off) % 1.0 - 0.5
    fy = rows % 1.0 - 0.5
    scale = np.clip(1.0 - (fx + 0.5) * 0.9 - 1.6 * fy * fy, 0, 1)
    body = step(0.19, 0.23, uu)
    relief = scale * body * 0.5
    c *= (1.0 - 0.16 * body * (1.0 - scale))[..., None]

    # The head: bronze, smooth, the gill cover's edge and the mouth on it.
    head = 1.0 - step(0.17, 0.215, uu + 0.022 * np.cos(vv * 4 * np.pi))
    c = mix(c, (0.30, 0.25, 0.11), head * 0.55 * step(-0.6, 0.2, height))
    edge = uu - (0.198 - 0.05 * (height + 0.15) ** 2)
    gill = np.exp(-(edge / 0.0032) ** 2) * (height < 0.62) * (height > -0.93)
    inner = np.exp(-((edge + 0.045) / 0.003) ** 2) * (height < 0.35) * (height > -0.7) * 0.5
    c *= (1 - 0.72 * gill - 0.4 * inner)[..., None]
    relief -= gill * 1.6 + inner * 0.8
    lip = np.exp(-((height + 0.18 + uu * 3.2) / 0.05) ** 2) * (uu < 0.068) * (uu > 0.002)
    c *= (1 - 0.8 * lip)[..., None]
    relief -= lip * 1.5

    # The line along its side.
    line = np.exp(-((height - 0.08) / 0.018) ** 2) * step(0.2, 0.24, uu)
    c *= (1 - 0.28 * line)[..., None]
    relief -= line * 0.4

    # Spots: dark ones thick over the back, red ones along the side, each
    # in a pale ring.
    around = 2 * np.pi * 0.085
    for red in (False, True):
        for _ in range(46 if red else 250):
            su = rng.uniform(0.21 if red else 0.06, 0.86)
            side = rng.choice((0.0, 1.0))
            sv = rng.normal(0.24, 0.035) if red else abs(rng.normal(0.0, 0.13))
            if sv > 0.31:
                continue
            sv = sv if side == 0.0 else 1.0 - sv
            r = rng.uniform(0.0042, 0.0068) if red else rng.uniform(0.0032, 0.0066)
            i0, i1 = int((su - 0.02) / 0.9 * w), int((su + 0.02) / 0.9 * w) + 1
            j0, j1 = int((sv - 0.045) * h), int((sv + 0.045) * h) + 1
            js = np.arange(j0, j1) % h
            iss = np.arange(max(i0, 0), min(i1, w))
            du = u[iss] - su
            dv = (np.arange(j0, j1) + 0.5) / h - sv
            d = np.sqrt((du[None, :] * rng.uniform(0.85, 1.1)) ** 2 + (dv[:, None] * around) ** 2) / r
            d += 0.18 * (mottle[np.ix_(js, iss)] - 0.5)
            patch = c[np.ix_(js, iss)]
            ring = np.exp(-((d - 1.35) / 0.3) ** 2) * (0.6 if red else 0.3)
            spot = 1 - step(0.75, 1.1, d)
            patch = mix(patch, (0.74, 0.66, 0.45), ring)
            patch = mix(patch, (0.62, 0.13, 0.05) if red else (0.06, 0.055, 0.04), spot * 0.92)
            c[np.ix_(js, iss)] = patch

    gy, gx = np.gradient(relief)
    n = np.dstack([-gx * 2.4, -gy * 2.4, np.ones_like(relief)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return image("trout_skin", np.clip(c, 0, 1)), image("trout_relief", n * 0.5 + 0.5, data=True)


def paint_fin(name, colour, edge, w=256, h=256):
    """A fin's skin: rays fanning out over a thin web."""
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    uu, vv = np.meshgrid(u, v)
    rays = np.abs(np.sin(uu * np.pi * 15)) ** 0.6
    c = np.zeros((h, w, 3)) + np.array(colour)
    c *= (0.62 + 0.38 * rays)[..., None]
    k = np.clip((vv - 0.7) / 0.3, 0, 1)[..., None]
    c = c * (1 - k) + np.array(edge) * k
    r = np.random.default_rng(9)
    for _ in range(14):
        d = np.hypot((uu - r.uniform(0.1, 0.9)) * 1.0, vv - r.uniform(0.1, 0.65))
        c *= (1 - 0.6 * np.exp(-(d / 0.035) ** 2))[..., None]
    return image(name, np.clip(c, 0, 1))


def image(name, rgb, data=False):
    h, w = rgb.shape[:2]
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = rgb
    img = bpy.data.images.new(name, w, h, alpha=False, is_data=data)
    img.pixels.foreach_set(px.ravel())
    img.file_format = "PNG"
    img.pack()
    return img


def weights_at(t):
    """How much each bone of the spine moves what's `t` along it."""
    mids = [(a + b) / 2 for a, b in zip(SPINE, SPINE[1:] + (1.0,))]
    if t <= mids[0]:
        return [(0, 1.0)]
    for i in range(len(mids) - 1):
        if t <= mids[i + 1]:
            k = (t - mids[i]) / (mids[i + 1] - mids[i])
            return [(i, 1 - k), (i + 1, k)]
    return [(len(mids) - 1, 1.0)]


def fin(b, mat, root, tips, across=(0.0, 0.0), rows=5):
    """A fin over the points `root` along the body to `tips`, both sides of
    it, each (t, side, up); bellied by `across`, side and up."""
    n = len(root)
    for turned in (False, True):
        grid = []
        for r in range(rows + 1):
            k = r / rows
            belly = math.sin(k * math.pi) * 0.5
            pts = []
            for a, c in zip(root, tips):
                p = [a[i] + (c[i] - a[i]) * k for i in range(3)]
                pts.append(place(p[0], p[1] + across[0] * belly, p[2] + across[1] * belly))
            grid.append(b.add(pts))
        for r in range(rows):
            for i in range(n - 1):
                q = [grid[r] + i, grid[r] + i + 1, grid[r + 1] + i + 1, grid[r + 1] + i]
                uv = [(i / (n - 1), r / rows), ((i + 1) / (n - 1), r / rows),
                      ((i + 1) / (n - 1), (r + 1) / rows), (i / (n - 1), (r + 1) / rows)]
                if turned:
                    q, uv = q[::-1], uv[::-1]
                b.face(q, uv, mat)


def spread(a, b, n, bow=(0.0, 0.0, 0.0)):
    return [tuple(a[i] + (b[i] - a[i]) * k / (n - 1) + bow[i] * math.sin(math.pi * k / (n - 1)) for i in range(3))
            for k in range(n)]


def build(out_dir):
    common.reset()
    rng = np.random.default_rng(11)
    skin, relief = paint(rng)
    m_skin = common.material("trout", colour=skin, normal=relief, roughness=0.5)
    m_fin = common.material("trout_fin", colour=paint_fin("trout_fin", (0.47, 0.37, 0.18), (0.36, 0.27, 0.13)), roughness=0.45)
    m_low = common.material("trout_low_fin", colour=paint_fin("trout_low_fin", (0.62, 0.42, 0.18), (0.8, 0.72, 0.55)), roughness=0.45)
    m_pupil = common.material("trout_pupil", base=(0.004, 0.004, 0.005, 1), roughness=0.08)
    m_iris = common.material("trout_iris", base=(0.42, 0.27, 0.07, 1), roughness=0.2, metallic=0.4)
    b = common.MeshBuilder()
    # The body, ring by ring, closer together at the head.
    ts = [0.9 * (k / RINGS) ** 1.35 for k in range(RINGS + 1)]
    rings = [b.add([ring_point(t, 2 * math.pi * s / SIDES) for s in range(SIDES + 1)]) for t in ts]
    for i in range(RINGS):
        for s in range(SIDES):
            q = [rings[i] + s, rings[i + 1] + s, rings[i + 1] + s + 1, rings[i] + s + 1]
            u0, u1, v0, v1 = ts[i] / 0.9, ts[i + 1] / 0.9, s / SIDES, (s + 1) / SIDES
            b.face(q, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], m_skin)
    # Its fins: tail, back, the small one before the tail, and those under.
    top = spread((0.895, 0, 0.04), (0.895, 0, -0.04), 13)
    tail = [(0.985 + 0.03 * abs(2 * k / 12 - 1) ** 1.6, 0, 0.125 - 0.25 * k / 12) for k in range(13)]
    fin(b, m_fin, top, tail)
    fin(b, m_fin, spread((0.4, 0, 0.096), (0.54, 0, 0.088), 11), spread((0.47, 0, 0.185), (0.585, 0, 0.125), 11, (0, 0, 0.012)))
    fin(b, m_fin, spread((0.745, 0, 0.055), (0.775, 0, 0.05), 5), spread((0.775, 0, 0.083), (0.8, 0, 0.066), 5, (0, 0, 0.006)), rows=3)
    fin(b, m_low, spread((0.69, 0, -0.06), (0.76, 0, -0.047), 8), spread((0.75, 0, -0.135), (0.79, 0, -0.082), 8, (0, 0, -0.006)))
    for side in (1, -1):
        fin(b, m_low, spread((0.205, side * 0.045, -0.055), (0.225, side * 0.042, -0.068), 8),
            spread((0.3, side * 0.125, -0.085), (0.262, side * 0.08, -0.125), 8, (0.012, side * 0.006, -0.006)), across=(0, 0.012))
        fin(b, m_low, spread((0.5, side * 0.022, -0.09), (0.535, side * 0.02, -0.088), 7),
            spread((0.57, side * 0.06, -0.135), (0.585, side * 0.035, -0.115), 7, (0.006, 0, -0.004)))
    body = b.build("trout")
    # Eyes: a ball each, its pole out to the side, black in the middle.
    e = common.MeshBuilder()
    for side in (1, -1):
        middle = Vector(ring_point(0.082, side * 1.05))
        middle.x *= 0.8
        r = 0.0135 * LENGTH
        rows, cols = 9, 16
        at = []
        for i in range(rows + 1):
            p = math.pi * 0.62 * i / rows
            at.append(e.add([tuple(middle + Vector((side * math.cos(p) * r * 0.8, math.sin(p) * math.cos(a) * r,
                                                    math.sin(p) * math.sin(a) * r)))
                             for a in (2 * math.pi * k / cols for k in range(cols + 1))]))
        for i in range(rows):
            for k in range(cols):
                q = [at[i] + k, at[i + 1] + k, at[i + 1] + k + 1, at[i] + k + 1]
                if side < 0:
                    q = q[::-1]
                e.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], m_pupil if i < 3 else m_iris)
    eyes = e.build("trout_eyes")
    arm = bpy.data.armatures.new("spine")
    rig = bpy.data.objects.new("spine", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    before = None
    for i, (a, z) in enumerate(zip(SPINE, SPINE[1:] + (1.0,))):
        bone = arm.edit_bones.new("spine_%d" % i)
        bone.head, bone.tail = place(a), place(z)
        bone.parent = before
        before = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in (body, eyes):
        # The ring's two ends meet along the back and are lit as one.
        normals = [v.normal.copy() for v in ob.data.vertices]
        for r in rings if ob is body else []:
            normals[r] = normals[r + SIDES] = (normals[r] + normals[r + SIDES]).normalized()
        ob.data.normals_split_custom_set_from_vertices(normals)
        groups = [ob.vertex_groups.new(name="spine_%d" % i) for i in range(len(SPINE))]
        for v in ob.data.vertices:
            for i, k in weights_at(v.co.y / LENGTH + 0.42):
                groups[i].add([v.index], k, "REPLACE")
        ob.parent = rig
        ob.modifiers.new("spine", "ARMATURE").object = rig
    path = os.path.join(out_dir, "trout.glb")
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=False, export_yup=True,
                              export_image_format="AUTO", export_animations=False)
    print("FISH", path, len(body.data.vertices), "vertices")


build(sys.argv[sys.argv.index("--") + 1])
