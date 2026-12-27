# Grows the valley's trees: broadleaf trees whose trunk splits into limbs,
# branches and twigs, and pines with whorls of drooping branches up a
# straight trunk. Branches are tapering tubes in ambientCG bark; leaves
# are cards cut from photographs of real leaves (ambientCG LeafSet024 and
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

# In place of how many leaf cards to keep: none, a solid crown instead.
SOLID = 0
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


def solid(tree, trunk_pts, trunk_r, tufts, height, leaf_img, bark, shade, out_path):
    """The tree as it's seen from hundreds of metres off, solid: no leaf
    is wide enough there to be cut from a card, so its crown is a few
    closed shapes about where its leaves are (`tufts`), in their colour
    as it looks from there, dark between them. A pine's is skirts of
    needles one over another, a broadleaf's lumps about its limbs."""
    px = np.empty(leaf_img.size[0] * leaf_img.size[1] * 4, dtype=np.float32)
    leaf_img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    seen = px[px[:, 3] > 0.5][:, :3]
    lin = np.where(seen <= 0.04045, seen / 12.92, ((seen + 0.055) / 1.055) ** 2.4).mean(axis=0) * shade
    crown = common.material("crown", base=(float(lin[0]), float(lin[1]), float(lin[2]), 1), roughness=0.9)
    b = common.MeshBuilder()
    tube(b, Branch([trunk_pts[0], trunk_pts[len(trunk_pts) // 2], trunk_pts[-1]],
                   [trunk_r[0], trunk_r[len(trunk_r) // 2], trunk_r[-1]], 0), 3, bark, 1.0)
    rng = random.Random(int(height * 10))
    at = np.array([tuple(p) for p in tufts])
    if tree == "pine":
        low, high = at[:, 2].min(), height
        layers = 7
        for k in range(layers):
            z0 = low + (high - low) * k / layers
            z1 = low + (high - low) * min(1.0, (k + 1.7) / layers)
            near = at[(at[:, 2] > z0 - 0.3) & (at[:, 2] < z0 + (high - low) / layers)]
            if len(near) < 3:
                continue
            reach = np.percentile(np.hypot(near[:, 0], near[:, 1]), 92)
            points = 11
            turn = rng.random() * math.tau
            ring = []
            for i in range(points * 2):
                a = turn + i * math.pi / points
                r = reach * ((1.08 if i % 2 == 0 else 0.62) + rng.uniform(-0.12, 0.12))
                ring.append((math.cos(a) * r, math.sin(a) * r, z0 - (0.25 if i % 2 == 0 else -0.15) * (high - low) / layers))
            s = b.add(ring)
            top = b.add([(0.0, 0.0, z1)])
            under = b.add([(0.0, 0.0, z0 + 0.35 * (z1 - z0))])
            for i in range(points * 2):
                j = (i + 1) % (points * 2)
                b.face([s + i, s + j, top], [(0, 0), (1, 0), (0.5, 1)], crown)
                b.face([s + j, s + i, under], [(0, 0), (1, 0), (0.5, 1)], crown)
    else:
        # Lumps: the leaves gathered about a few middles, each gathering's
        # outline closed over.
        middles = at[np.array(rng.sample(range(len(at)), 9))]
        for _ in range(6):
            nearest = np.argmin(((at[:, None] - middles[None]) ** 2).sum(axis=2), axis=1)
            middles = np.array([at[nearest == k].mean(axis=0) if (nearest == k).any() else middles[k] for k in range(9)])
        for k in range(9):
            mine = at[nearest == k]
            if len(mine) < 8:
                continue
            bm = bmesh.new()
            for p in {tuple(np.round(q / 0.7) * 0.7) for q in mine}:
                bm.verts.new(p)
            hull = bmesh.ops.convex_hull(bm, input=bm.verts)
            faces = [f for f in hull["geom"] if isinstance(f, bmesh.types.BMFace)]
            bmesh.ops.recalc_face_normals(bm, faces=faces)
            bm.verts.ensure_lookup_table()
            s = b.add([tuple(v.co) for v in bm.verts])
            bm.verts.index_update()
            for f in faces:
                b.face([s + v.index for v in f.verts], [(0, 0), (1, 0), (0, 1), (1, 1)][:len(f.verts)], crown)
            bm.free()
    ob = b.build("crown")
    common.export(out_path, [], [ob])
    print("TREE", os.path.basename(out_path), len(b.faces), "faces, solid")


def broadleaf(seed, height, out_path, spec=BROADLEAF, trunk=0.62, keep=1):
    """A broadleaf tree; with `keep` above 1, the same tree for further
    off, one leaf card in `keep` made as much larger as keeps the canopy as
    full, its branches with fewer sides and its finest twigs left bare."""
    common.reset()
    rng = random.Random(seed)
    bark = common.surface_material("bark_beech", "Bark012", base=(0.62, 0.58, 0.55, 1))
    leaf_img = common.with_alpha(common.surface_file("LeafSet024", "Color", fmt="PNG"),
                                 common.surface_file("LeafSet024", "Opacity", fmt="PNG"), "leaf_beech")
    leaf = common.material("leaf_beech", colour=leaf_img, normal=common.surface_file("LeafSet024", "NormalGL", fmt="PNG"),
                           roughness=0.55, alpha=True)
    branches = []
    trunk_len = height * trunk
    grow(rng, Vector((0, 0, -0.2)), Vector((rng.gauss(0, 0.05), rng.gauss(0, 0.05), 1)).normalized(),
         trunk_len, height * 0.025, 0, spec, branches)
    b = common.MeshBuilder()
    cells = [(c / 3, r / 3, (c + 1) / 3, (r + 1) / 3) for r in range(3) for c in range(3)]
    leaves = 0
    if keep == SOLID:
        solid("broadleaf", branches[0].points, branches[0].radii,
              [p for br in branches if br.level >= 2 for p in br.points[1:]], height, leaf_img, bark, 0.62, out_path)
        return
    for br in branches:
        sides = {0: 14, 1: 9, 2: 6}.get(br.level, 4)
        if keep > 1:
            sides = max(3, sides // (2 if keep < 8 else 3))
        if br.level == 0:
            # A flare where the trunk meets the ground.
            for i in range(min(4, len(br.radii))):
                br.radii[i] *= 1.0 + 0.5 * (1 - i / 4)
        # Far off, only the trunk and the limbs off it show through.
        if keep == 1 or br.level < (2 if keep >= 24 else 3):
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
    common.export(out_path, [("leaf", "leaf")], [ob])
    print("TREE", os.path.basename(out_path), len(branches), "branches", leaves, "leaves")


def pine(seed, height, out_path, keep=1):
    """A pine; with `keep` above 1, the same tree for further off, as
    `broadleaf` makes it."""
    common.reset()
    rng = random.Random(seed)
    bark = common.surface_material("bark_pine", "Bark014")
    sprig_img, sprig_bend = needle_sprigs()
    sprig = common.material("sprig_pine", colour=sprig_img, normal=sprig_bend, roughness=0.75, alpha=True)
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
        trunk_pts.append(Vector((0, 0, -0.2)) + lean * height * t)
        trunk_r.append(max(r0 * (1 - t) ** 0.9, 0.01) * (1.4 if i == 0 else 1.0))
    tube(b, Branch(trunk_pts, trunk_r, 0), 12 if keep == 1 else 6, bark, 1.0)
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
    if keep == SOLID:
        solid("pine", trunk_pts, trunk_r, [p for br in branches for p in br.points[1:]], height, sprig_img, bark, 0.55,
              out_path)
        return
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
    for name, seed, height, spec, trunk in (("beech_a", 3, 13.0, BROADLEAF, 0.62), ("beech_b", 11, 10.0, BROADLEAF, 0.62),
                                            ("street_a", 31, 9.0, STREET, 0.8), ("street_b", 47, 8.0, STREET, 0.8)):
        # Each at full detail, then lighter for further off.
        for suffix, keep in (("", 1), ("_lod1", 3), ("_lod2", 8), ("_lod3", 24), ("_lod4", SOLID)):
            if only and suffix not in only and name[:-2] not in only:
                continue
            broadleaf(seed, height, os.path.join(out_dir, name + suffix + ".glb"), spec, trunk, keep)
    for name, seed, height in (("pine_a", 5, 17.0), ("pine_b", 23, 13.0)):
        for suffix, keep in (("", 1), ("_lod1", 3), ("_lod2", 8), ("_lod3", 24), ("_lod4", SOLID)):
            if only and suffix not in only and name[:-2] not in only:
                continue
            pine(seed, height, os.path.join(out_dir, name + suffix + ".glb"), keep)


main()
