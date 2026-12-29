# Grows the valley's trees: broadleaf trees whose trunk splits into limbs,
# branches and twigs, and pines with whorls of drooping branches up a
# straight trunk. Trunks are cut into the relief of Poly Haven's scanned
# bark (CC0) and spread into roots at their foot; branches are tapering
# tubes in it; leaves are cards cut from photographs of real leaves (ambientCG LeafSet024 and
# LeafSet019, CC0), folded along the midrib, their outline cut by alpha.
# Each tree is written as a glb into the folder given. Run it as
# `blender -b --python scripts/blender/trees.py -- OUTDIR`.
import bpy
import bmesh
import math
import numpy as np
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from mathutils import Matrix, Quaternion, Vector

GOLDEN = math.radians(137.5)
UP = Vector((0, 0, 1))


def perpendicular(d):
    side = d.cross(UP if abs(d.z) < 0.95 else Vector((1, 0, 0)))
    return side.normalized()


def bend(d, by, rng, wobble):
    """`d` nudged by `by` and a little at random."""
    n = d + by + Vector((rng.gauss(0, wobble), rng.gauss(0, wobble), rng.gauss(0, wobble)))
    return n.normalized()


class Branch:
    def __init__(self, points, radii, level):
        self.points = points
        self.radii = radii
        self.level = level


def grow(rng, start, direction, length, radius, level, spec, out):
    """Grows a branch of `length` from `start` along `direction`, its
    children after it, into `out`."""
    step = max(0.06, min(0.4, length / 10))
    count = max(3, int(length / step))
    points = [start.copy()]
    radii = [radius]
    d = direction.copy()
    p = start.copy()
    for i in range(1, count + 1):
        t = i / count
        pull = UP * spec["rise"][level] + Vector((0, 0, -1)) * spec["droop"][level] * t
        d = bend(d, pull * 0.08, rng, spec["wobble"][level])
        p = p + d * (length / count)
        points.append(p.copy())
        radii.append(max(radius * (1 - t * (1 - spec["taper"])), 0.003))
    b = Branch(points, radii, level)
    out.append(b)
    if level + 1 >= len(spec["children"]):
        return
    n = spec["children"][level]
    lo, hi = spec["span"][level]
    turn = rng.random() * math.tau
    for k in range(n):
        t = lo + (hi - lo) * (k + rng.random() * 0.8) / n
        i = min(int(t * count), count - 1)
        base = points[i]
        along = (points[i + 1] - points[i]).normalized()
        turn += GOLDEN + rng.gauss(0, 0.3)
        side = perpendicular(along)
        side = Quaternion(along, turn) @ side
        angle = math.radians(spec["angle"][level] + rng.gauss(0, 8))
        child_dir = (along * math.cos(angle) + side * math.sin(angle)).normalized()
        shrink = spec["length"][level] * (1 - spec["shorter"][level] * t) * (0.8 + rng.random() * 0.4)
        child_r = max(radii[i] * spec["thin"][level], 0.003)
        grow(rng, base, child_dir, length * shrink, child_r, level + 1, spec, out)


# What leaves look like all together, linear: what a leaf's own colour is
# scaled to, darker and less yellow than one picked and photographed alone.
BEECH = (0.047, 0.078, 0.021)
PLANE = (0.056, 0.082, 0.026)
SPRUCE = (0.044, 0.068, 0.027)


def coloured(img, wanted):
    """`img`, brought to the linear colour `wanted` on the average of what
    isn't clear, and what's clear filled with it: seen small, or in a wet
    street, the colour under the clear parts bleeds in."""
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    c = px[:, :3]
    light = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    solid = px[:, 3] > 0.5
    light = np.clip(light * (np.array(wanted) / light[solid].mean(axis=0)), 0.0, 1.0)
    light[~solid] = wanted
    px[:, :3] = np.where(light <= 0.0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - 0.055)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def bark_of(name, base=(1, 1, 1, 1)):
    """Poly Haven's bark `name` as a material, and its relief, 0 to 1."""
    m = common.material("bark_" + name, colour=common.scanned(name, "diff"), normal=common.scanned(name, "nor_gl"),
                        rough=common.scanned(name, "rough"), base=base, roughness=1.0)
    img = common.load_image(common.scanned(name, "disp"), colour=False)
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    relief = px.reshape(img.size[1], img.size[0], 4)[:, :, 0]
    lo, hi = np.percentile(relief, (2, 98))
    return m, np.clip((relief - lo) / max(hi - lo, 1e-4), 0, 1)


def trunk_tube(builder, b, keep, bark, relief, deep, rng):
    """The trunk along branch `b`, its bark cut `deep` metres into it and
    its foot spread into roots; plainer the fewer leaves `keep` leaves it."""
    sides, step = {1: (34, 0.09), 3: (16, 0.3)}.get(keep, (8, 0.8))
    # Its points again, `step` apart.
    along = [0.0]
    for p, q in zip(b.points, b.points[1:]):
        along.append(along[-1] + (q - p).length)
    n = max(4, int(along[-1] / step))
    at = np.linspace(0, along[-1], n + 1)
    xyz = [np.interp(at, along, [p[k] for p in b.points]) for k in range(3)]
    radii = np.interp(at, along, b.radii)
    roots = rng.randint(4, 6)
    turns = [rng.random() * math.tau for _ in range(3)]
    around = round(max(b.radii[0] * math.tau * 1.05, 1.0))
    rings = []
    for i in range(n + 1):
        up = xyz[2][i]
        foot = math.exp(-max(up, 0.0) / 0.42)
        ring = []
        for s in range(sides + 1):
            a = s / sides * math.tau
            lobes = 0.5 + 0.5 * math.cos(roots * a + turns[0] + 0.7 * math.sin(a + turns[1]))
            r = radii[i] * (1.0 + foot * (0.35 + 1.15 * lobes ** 2)) * (1.0 + 0.05 * math.sin(2 * a + turns[2] + up * 0.7))
            if keep == 1:
                y, x = int(at[i] * 1.05 * relief.shape[0]) % relief.shape[0], int(s / sides * around * relief.shape[1]) % relief.shape[1]
                r += (float(relief[y, x]) - 0.6) * min(deep, radii[i] * 0.22)
            ring.append((xyz[0][i] + math.cos(a) * r, xyz[1][i] + math.sin(a) * r, up))
        rings.append(builder.add(ring))
    for i in range(n):
        for s in range(sides):
            a, c = rings[i] + s, rings[i + 1] + s
            u0, u1 = s / sides * around, (s + 1) / sides * around
            builder.face([a, a + 1, c + 1, c], [(u0, at[i] * 1.05), (u1, at[i] * 1.05), (u1, at[i + 1] * 1.05), (u0, at[i + 1] * 1.05)],
                         bark)


def tube(builder, b, sides, bark, bark_scale):
    """A tube round branch `b`, `sides` round, its bark tiled about a metre
    across whatever its girth."""
    rings = []
    n = len(b.points)
    frame = perpendicular((b.points[1] - b.points[0]).normalized())
    along_total = 0.0
    vs = []
    for i in range(n):
        if i < n - 1:
            d = (b.points[i + 1] - b.points[i]).normalized()
        frame = (frame - d * frame.dot(d)).normalized()
        other = d.cross(frame)
        if i > 0:
            along_total += (b.points[i] - b.points[i - 1]).length
        ring = []
        for s in range(sides + 1):
            a = s / sides * math.tau
            ring.append(b.points[i] + (frame * math.cos(a) + other * math.sin(a)) * b.radii[i])
        rings.append(builder.add(ring))
        vs.append(along_total)
    girth = max(b.radii[0] * math.tau, 0.05)
    u_scale = round(max(girth * bark_scale, 1.0))
    for i in range(n - 1):
        for s in range(sides):
            a = rings[i] + s
            c = rings[i + 1] + s
            u0 = s / sides * u_scale
            u1 = (s + 1) / sides * u_scale
            builder.face([a, a + 1, c + 1, c],
                         [(u0, vs[i] * bark_scale), (u1, vs[i] * bark_scale),
                          (u1, vs[i + 1] * bark_scale), (u0, vs[i + 1] * bark_scale)], bark)


# How many kinds of leaf the shaders tell apart, as `LEAF_KINDS` in
# season.glsl has it.
LEAF_KINDS = 16


def leaf_card(builder, at, along, out, size, cell, leaf_mat, rng, fold=0.25, aspect=0.6):
    """A leaf card from `at` pointing along `along`, its face toward
    `out`, folded along its midrib, showing atlas cell `cell` (u0, v0, u1,
    v1)."""
    side = along.cross(out).normalized()
    normal = side.cross(along).normalized()
    w = size * aspect * 0.5
    lift = normal * w * fold
    base = at
    tip = at + along * size
    pts = [base, at + along * size * 0.3 - side * w + lift, at + along * size * 0.75 - side * w * 0.8 + lift,
           tip, at + along * size * 0.75 + side * w * 0.8 + lift, at + along * size * 0.3 + side * w + lift]
    u0, v0, u1, v1 = cell
    # The whole part of its u, which repeats, tells it from other leaves:
    # each turns and falls in its own time.
    # By where it grows, so a tree's lighter models agree on it.
    own = int(abs(at.x * 7919.3 + at.y * 5171.9 + at.z * 3301.7) * 10) % LEAF_KINDS
    u0, u1 = u0 + own, u1 + own
    um = (u0 + u1) / 2
    uvs = [(um, v0), (u0, v0 + (v1 - v0) * 0.3), (u0, v0 + (v1 - v0) * 0.75), (um, v1),
           (u1, v0 + (v1 - v0) * 0.75), (u1, v0 + (v1 - v0) * 0.3)]
    s = builder.add(pts)
    for tri in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)):
        builder.face([s + t for t in tri], [uvs[t] for t in tri], leaf_mat)


def sprig_card(builder, at, along, out, length, cell, mat):
    """A flat sprig card, `length` long, from `at` along `along`."""
    side = along.cross(out).normalized()
    u0, v0, u1, v1 = cell
    width = length * (v1 - v0) / max(u1 - u0, 1e-6)
    pts = [at - side * width * 0.5, at + along * length - side * width * 0.5,
           at + along * length + side * width * 0.5, at + side * width * 0.5]
    s = builder.add(pts)
    builder.face([s, s + 1, s + 2, s + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)


def needle_sprigs():
    """Two sprigs of spruce drawn needle by needle, one over the other: a
    shoot with side shoots off it, needles thick along each, as an image
    with alpha and its normal map."""
    w, h = 1024, 1024
    rng = np.random.default_rng(12)
    colour = np.zeros((h, w, 3), dtype=np.float32)
    colour[:] = (0.25, 0.35, 0.15)
    alpha = np.zeros((h, w), dtype=np.float32)
    bend = np.zeros((h, w, 3), dtype=np.float32)
    bend[:] = (0.5, 0.5, 1.0)

    def stroke(p, q, wide, tint):
        """A round needle or twig from `p` to `q`, thinning to its end."""
        x0, x1 = int(max(min(p[0], q[0]) - wide - 1, 0)), int(min(max(p[0], q[0]) + wide + 2, w))
        y0, y1 = int(max(min(p[1], q[1]) - wide - 1, 0)), int(min(max(p[1], q[1]) + wide + 2, h))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.array(q) - np.array(p)
        long = max(np.hypot(*d), 1e-3)
        d = d / long
        t = np.clip((xx - p[0]) * d[0] + (yy - p[1]) * d[1], 0, long)
        side = -(xx - p[0]) * d[1] + (yy - p[1]) * d[0]
        off = np.hypot(xx - p[0] - d[0] * t, yy - p[1] - d[1] * t)
        r = wide * (1.0 - 0.55 * (t / long) ** 3)
        inside = off < r
        s = np.clip(side / r, -1, 1)[inside]
        lit = 1.0 + 0.18 * (t / long)[inside]
        colour[y0:y1, x0:x1][inside] = np.array(tint)[None] * (lit * (1.0 - 0.25 * np.abs(s)))[:, None]
        alpha[y0:y1, x0:x1][inside] = 1.0
        n = np.stack([-d[1] * s * 0.8, d[0] * s * 0.8, np.sqrt(1 - 0.64 * s * s)], axis=1)
        bend[y0:y1, x0:x1][inside] = n * 0.5 + 0.5

    def shoot(p, heading, long, needle):
        """A twig from `p`, its needles swept toward its end."""
        p = np.array(p, dtype=np.float32)
        points = [p]
        steps = int(long / 13)
        turn = 0.0
        for _ in range(steps):
            turn += rng.normal(0, 0.012)
            p = p + 13 * np.array([math.cos(heading + turn), math.sin(heading + turn)])
            points.append(p)
        needles = []
        for k, at in enumerate(points):
            reach = needle * (1.0 - 0.45 * (k / max(steps, 1)) ** 2)
            for way in (-1, 1, -1, 1):
                a = heading + turn + way * rng.uniform(0.55, 1.05) + rng.normal(0, 0.1)
                l = reach * rng.uniform(0.75, 1.1) * (1.0 if way else 0.5)
                g = rng.uniform(0.7, 1.3)
                tint = (0.25 * g + 0.04 * rng.random(), 0.36 * g, 0.14 * g + 0.04 * rng.random())
                needles.append((at + rng.normal(0, 2, 2), at + l * np.array([math.cos(a), math.sin(a)]), rng.uniform(1.9, 2.8), tint))
        for i in range(len(points) - 1):
            stroke(points[i], points[i + 1], 4.5 * (1 - 0.5 * i / len(points)), (0.36, 0.26, 0.17))
        rng.shuffle(needles)
        for n in needles:
            stroke(*n)
    for row in range(2):
        mid = 256 + 512 * row
        for k in range(8):
            t = 0.1 + 0.095 * k
            way = 1 if (k + row) % 2 else -1
            shoot((20 + 960 * t, mid), way * rng.uniform(0.6, 0.8), 300 * (1.05 - t) ** 0.7 + 30, 52)
        shoot((12, mid), rng.normal(0, 0.02), 940, 60)
    made = []
    for name, px in (("sprig_spruce", np.concatenate([colour, alpha[..., None]], axis=2)),
                     ("sprig_spruce_normal", np.concatenate([bend, np.ones((h, w, 1), dtype=np.float32)], axis=2))):
        img = bpy.data.images.new(name, w, h, alpha=True)
        if name.endswith("normal"):
            img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(px.astype(np.float32).ravel())
        img.file_format = "PNG"
        img.pack()
        made.append(img)
    return made


BROADLEAF = dict(
    children=[7, 8, 11, 0],
    span=[(0.3, 0.97), (0.15, 0.95), (0.1, 0.95)],
    angle=[48, 50, 52],
    length=[0.78, 0.55, 0.42],
    shorter=[0.5, 0.4, 0.3],
    thin=[0.55, 0.5, 0.45],
    taper=0.35,
    rise=[1.0, 0.3, 0.15, 0.1],
    droop=[0.0, 0.25, 0.55, 0.5],
    wobble=[0.03, 0.08, 0.12, 0.15],
)

PINE_BRANCH = dict(
    children=[6, 0],
    span=[(0.2, 0.95)],
    angle=[55],
    length=[0.35],
    shorter=[0.4],
    thin=[0.5],
    taper=0.25,
    rise=[0.0, 0.1],
    droop=[1.1, 0.6],
    wobble=[0.05, 0.1],
)


# A street tree: its trunk clear of branches over people's heads, its
# crown narrower so it stands between the kerb and the fronts.
STREET = dict(BROADLEAF, span=[(0.5, 0.97), (0.15, 0.95), (0.1, 0.95)], angle=[38, 46, 52],
              length=[0.6, 0.5, 0.42])


def broadleaf(seed, height, out_path, spec=BROADLEAF, trunk=0.62, keep=1, bark_name="bark_brown_02", colour=BEECH):
    """A broadleaf tree; with `keep` above 1, the same tree for further
    off, one leaf card in `keep` made as much larger as keeps the canopy as
    full, its branches with fewer sides and its finest twigs left bare."""
    common.reset()
    rng = random.Random(seed)
    bark, relief = bark_of(bark_name, (0.8, 0.78, 0.76, 1))
    leaf_img = common.with_alpha(common.surface_file("LeafSet024", "Color", fmt="PNG"),
                                 common.surface_file("LeafSet024", "Opacity", fmt="PNG"), "leaf_beech")
    leaf = common.material("leaf_beech", colour=coloured(leaf_img, colour), normal=common.surface_file("LeafSet024", "NormalGL", fmt="PNG"),
                           roughness=0.55, alpha=True)
    branches = []
    trunk_len = height * trunk
    grow(rng, Vector((0, 0, -0.5)), Vector((rng.gauss(0, 0.05), rng.gauss(0, 0.05), 1)).normalized(),
         trunk_len, height * 0.025, 0, spec, branches)
    b = common.MeshBuilder()
    cells = [(c / 3, r / 3, (c + 1) / 3, (r + 1) / 3) for r in range(3) for c in range(3)]
    leaves = 0
    for br in branches:
        sides = {0: 14, 1: 9, 2: 6}.get(br.level, 4)
        if keep > 1:
            sides = max(3, sides // (2 if keep < 8 else 3))
        # Far off, only the trunk and the limbs off it show through.
        if br.level == 0:
            trunk_tube(b, br, keep, bark, relief, 0.05, random.Random(seed))
        elif keep == 1 or br.level < (2 if keep >= 24 else 3):
            tube(b, br, sides, bark, 1.2)
        if br.level >= 2:
            n = len(br.points)
            for i in range(1, n):
                for k in range(8 if br.level == 3 else 3):
                    p = br.points[i]
                    along = (br.points[i] - br.points[i - 1]).normalized()
                    side = perpendicular(along)
                    side = Quaternion(along, rng.random() * math.tau) @ side
                    d = (side * 0.8 + along * 0.4 + UP * 0.35 + Vector((rng.gauss(0, 0.2), rng.gauss(0, 0.2), rng.gauss(0, 0.2)))).normalized()
                    out = (UP * 0.8 + side * 0.4).normalized()
                    size = 0.13 * (0.8 + rng.random() * 0.5)
                    cell = rng.choice(cells)
                    # The same draws whatever's kept, so every model is
                    # one tree.
                    picked = rng.random()
                    if keep == 1 or picked < 1.0 / keep:
                        # A little larger than the area kept, so a canopy seen
                        # from far off stays as full as it looks up close.
                        leaf_card(b, p, d, out, size * math.sqrt(keep) * (1.0 if keep == 1 else 1.12), cell, leaf, rng)
                        leaves += 1
    ob = b.build("broadleaf")
    common.export(out_path, [("leaf", "broad")], [ob])
    print("TREE", os.path.basename(out_path), len(branches), "branches", leaves, "leaves")


def pine(seed, height, out_path, keep=1):
    """A pine; with `keep` above 1, the same tree for further off, as
    `broadleaf` makes it."""
    common.reset()
    rng = random.Random(seed)
    bark, relief = bark_of("pine_bark")
    sprig_img, sprig_bend = needle_sprigs()
    sprig = common.material("sprig_pine", colour=coloured(sprig_img, SPRUCE), normal=sprig_bend, roughness=0.75, alpha=True)
    bands = [(0.0, 0.0, 1.0, 0.5), (0.0, 0.5, 1.0, 1.0)]
    b = common.MeshBuilder()
    # A straight trunk, slightly leaning.
    lean = Vector((rng.gauss(0, 0.02), rng.gauss(0, 0.02), 1)).normalized()
    trunk_pts = []
    trunk_r = []
    n = int(height / 0.3)
    r0 = height * 0.02
    for i in range(n + 1):
        t = i / n
        trunk_pts.append(Vector((0, 0, -0.5)) + lean * height * t)
        trunk_r.append(max(r0 * (1 - t) ** 0.9, 0.01))
    trunk_tube(b, Branch(trunk_pts, trunk_r, 0), keep, bark, relief, 0.045, random.Random(seed))
    branches = []
    z = height * 0.25
    whorl = 0
    while z < height * 0.97:
        t = z / height
        reach = height * 0.32 * (1 - t) ** 0.85 + 0.25
        count = 5 + rng.randint(0, 2)
        turn = rng.random() * math.tau
        for k in range(count):
            a = turn + k * math.tau / count + rng.gauss(0, 0.2)
            d = Vector((math.cos(a), math.sin(a), 0.15 + rng.gauss(0, 0.05))).normalized()
            grow(rng, lean * z, d, reach * (0.85 + rng.random() * 0.3), r0 * 0.3 * (1 - t) + 0.01, 0, PINE_BRANCH, branches)
        z += 0.45 + rng.random() * 0.25
        whorl += 1
    sprigs = 0
    for br in branches:
        # Far off, only the trunk's bark is seen through the needles.
        if keep == 1 or (br.level == 0 and keep < 24):
            tube(b, br, (6 if br.level == 0 else 4) if keep == 1 else 3, bark, 1.0)
        for i in range(1, len(br.points)):
            p = br.points[i]
            along = (br.points[i] - br.points[i - 1]).normalized()
            for k in range(2):
                side = perpendicular(along)
                side = Quaternion(along, rng.random() * math.tau) @ side
                d = (along * 0.7 + side * 0.6 + Vector((0, 0, -0.15))).normalized()
                out = (UP * 0.7 + side * 0.3).normalized()
                size = 0.4 * (0.8 + rng.random() * 0.45)
                band = rng.choice(bands)
                if keep == 1 or rng.random() < 1.0 / keep:
                    sprig_card(b, p, d, out, size * (1.0 if keep == 1 else math.sqrt(keep) * 1.12), band, sprig)
                    sprigs += 1
    ob = b.build("pine")
    common.export(out_path, [("sprig", "leaf")], [ob])
    print("TREE", os.path.basename(out_path), len(branches), "branches", sprigs, "sprigs")


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    # Only the models whose names or suffixes follow the folder, or all.
    only = sys.argv[sys.argv.index("--") + 2:]
    beech, plane = ("bark_brown_02", BEECH), ("chinese_hackberry_bark", PLANE)
    for name, seed, height, spec, trunk, looks in (
            ("beech_a", 3, 13.0, BROADLEAF, 0.62, beech), ("beech_b", 11, 10.0, BROADLEAF, 0.62, beech),
            ("street_a", 31, 9.0, STREET, 0.8, plane), ("street_b", 47, 8.0, STREET, 0.8, plane)):
        # Each at full detail, then lighter for further off.
        for suffix, keep in (("", 1), ("_lod1", 3), ("_lod2", 8), ("_lod3", 24)):
            if only and suffix not in only and name[:-2] not in only:
                continue
            broadleaf(seed, height, os.path.join(out_dir, name + suffix + ".glb"), spec, trunk, keep, *looks)
    for name, seed, height in (("pine_a", 5, 17.0), ("pine_b", 23, 13.0)):
        for suffix, keep in (("", 1), ("_lod1", 3), ("_lod2", 8), ("_lod3", 24)):
            if only and suffix not in only and name[:-2] not in only:
                continue
            pine(seed, height, os.path.join(out_dir, name + suffix + ".glb"), keep)


main()
