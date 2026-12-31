# What the valley's people have on and over them when it rains: umbrellas,
# each opened, on a cane shaft with a crook, its grip at the origin and its
# shaft up; and raincoats with their hoods up, each cut to one person and
# whatever they wear, on that person's own skeleton, so it's drawn over
# them by the same joints. Reads the people scripts/blender/people.py made
# from the folder given first and writes into the one given second, or
# only those named after, run with this script as Blender's Python, the
# folders after the arguments' separator.
import json
import math
import os
import random
import struct
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import glb
from common import MeshBuilder
from boat import strip, tube

# Each umbrella's colour, and that of every other panel where it has two.
UMBRELLAS = [
    ((0.012, 0.012, 0.014), None), ((0.020, 0.035, 0.085), None), ((0.17, 0.016, 0.022), None),
    ((0.018, 0.060, 0.040), None), ((0.40, 0.37, 0.31), None), ((0.30, 0.018, 0.016), (0.55, 0.53, 0.48)),
    ((0.030, 0.030, 0.034), None), ((0.48, 0.27, 0.030), None),
]
RIBS = 8
# How far out from its shaft an umbrella reaches, how deep its dome is, and
# how high its top stands over the hand.
REACH = 0.53
DOME = 0.20
TOP = 0.80

# Who has a raincoat, by their number, and its colour.
COATS = {
    1: (0.62, 0.40, 0.045), 2: (0.020, 0.040, 0.085), 4: (0.085, 0.095, 0.050), 10: (0.60, 0.38, 0.040), 14: (0.030, 0.031, 0.035),
    16: (0.20, 0.028, 0.024), 17: (0.055, 0.115, 0.135), 18: (0.16, 0.165, 0.17), 20: (0.27, 0.22, 0.145), 22: (0.026, 0.050, 0.038),
}
# How far cloth stands off what's under it.
EASE = 0.022
# How fine the coat is modelled.
GRAIN = 0.013
ROUND = 48


def canopy(b, first, second, under):
    """The cloth: a panel between each two ribs, pulled in along its edge
    and sagging between them, and the same from below."""
    def rib(s):
        # Bent like a bow, flatter at the top than at the tip.
        a = s * 1.18
        return REACH * math.sin(a) / math.sin(1.18), TOP - DOME * (1 - math.cos(a)) / (1 - math.cos(1.18))
    down, across = 9, 7
    for k in range(RIBS):
        a0, a1 = k / RIBS * math.tau, (k + 1) / RIBS * math.tau
        rows = []
        for i in range(down + 1):
            row = []
            for j in range(across + 1):
                t = j / across
                sag = math.sin(t * math.pi)
                s = i / down * (1 - 0.085 * sag * (i / down) ** 3)
                r, z = rib(s)
                a = a0 + (a1 - a0) * t
                # A straight pull from rib to rib, not round between them.
                pull = math.cos(math.pi / RIBS) / math.cos((t - 0.5) * math.tau / RIBS)
                r *= 1 + (pull - 1) * 0.8
                row.append(Vector((r * math.cos(a), r * math.sin(a), z - 0.018 * sag * (i / down) ** 1.5)))
            rows.append(row)
        mat = second if second is not None and k % 2 else first
        strip(b, rows, mat, lambda i, j: (j / across * 0.4, i / down * 0.6))
        low = [[p - Vector((0, 0, 0.0025)) for p in row] for row in rows]
        strip(b, low, under, lambda i, j: (j / across * 0.4, i / down * 0.6), flip=True)
    return rib


def umbrella(name, first, second, out_dir):
    common.reset()
    b = MeshBuilder()
    cloth = common.material("cloth", base=(*first, 1), roughness=0.5)
    other = common.material("cloth_b", base=(*second, 1), roughness=0.5) if second else None
    under = common.material("cloth_under", base=(*[c * 0.55 for c in first], 1), roughness=0.75)
    steel = common.material("steel", base=(0.35, 0.35, 0.36, 1), roughness=0.35, metallic=1.0)
    cane = common.material("cane", base=(0.085, 0.038, 0.016, 1), roughness=0.35)
    rib = canopy(b, cloth, other, under)
    for k in range(RIBS):
        a = k / RIBS * math.tau
        out = Vector((math.cos(a), math.sin(a), 0))
        path = []
        for i in range(9):
            r, z = rib(i / 8 * 1.005)
            path.append(out * r + Vector((0, 0, z - 0.007)))
        tube(b, path, 0.0022, steel, sides=5)
        # The tip the cloth's sewn to, and the stretcher from the runner.
        tube(b, [path[-1], path[-1] + (path[-1] - path[-2]).normalized() * 0.016], 0.0034, steel, sides=6)
        r, z = rib(0.5)
        tube(b, [Vector((0, 0, TOP - 0.24)) + out * 0.012, out * r + Vector((0, 0, z - 0.012))], 0.0022, steel, sides=5)
    tube(b, [Vector((0, 0, -0.10)), Vector((0, 0, TOP + 0.02))], 0.0055, steel, sides=10)
    tube(b, [Vector((0, 0, TOP - 0.27)), Vector((0, 0, TOP - 0.22))], 0.011, steel, sides=10)
    tube(b, [Vector((0, 0, TOP - 0.004)), Vector((0, 0, TOP + 0.018)), Vector((0, 0, TOP + 0.075))], 0.007, steel, sides=8, taper=lambda t: 1.6 - 1.2 * t)
    # The grip and its crook.
    crook = [Vector((0, 0, 0.075)), Vector((0, 0, 0.0)), Vector((0, 0, -0.075))]
    for i in range(1, 13):
        a = i / 12 * math.pi * 1.08
        crook.append(Vector((0.042 - 0.042 * math.cos(a), 0, -0.075 - 0.042 * math.sin(a))))
    tube(b, crook, 0.0115, cane, sides=12)
    end = (crook[-1] - crook[-2]).normalized()
    tube(b, [crook[-1] + end * 0.0115 * math.sin(a) for a in (0, 0.5, 1.0, 1.35, 1.55)], 0.0115, cane, sides=12, taper=lambda t: math.cos(t * 1.55))
    b.build(name)
    common.export(os.path.join(out_dir, name + ".glb"), [])
    print("UMBRELLA", name)


def hull_ring(points, centre, grow, bearings=ROUND):
    """How far out a string pulled round `points`, seen along their third
    way, is from `centre` at each of so many `bearings`, let out by `grow`."""
    out = np.zeros(bearings)
    if len(points) == 0:
        return out
    p = points[:, :2] - centre
    # The furthest any point reaches along each way, then the nearest any
    # of the lines square to those ways crosses each bearing.
    ways = np.arange(bearings) / bearings * math.tau
    d = np.stack([np.cos(ways), np.sin(ways)], axis=1)
    support = (p @ d.T).max(axis=0) + grow
    for k in range(bearings):
        c = d @ d[k]
        ok = c > 0.05
        out[k] = np.min(support[ok] / c[ok])
    return np.maximum(out, 0.01)


def closed_loft(rows, name):
    """A closed skin over rings `rows` of points, for the coat to be made
    from."""
    n = len(rows[0])
    verts = [tuple(p) for row in rows for p in row]
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    for i, turn in ((0, -1), (len(rows) - 1, 1)):
        faces.append(tuple(i * n + j for j in range(n))[::turn])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    grid = bmesh.new()
    grid.from_mesh(me)
    bmesh.ops.recalc_face_normals(grid, faces=grid.faces)
    grid.to_mesh(me)
    grid.free()
    return ob


def crinkled(name, side=512):
    """The relief of light waterproof cloth, as a map of its normals that
    repeats: creases every way, fine and sharp."""
    rng = np.random.default_rng(7)
    x = np.arange(side) / side * math.tau
    h = np.zeros((side, side))
    for _ in range(70):
        kx, ky = rng.integers(-9, 10, 2)
        if kx == 0 and ky == 0:
            continue
        wave = np.sin(kx * x[None, :] + ky * x[:, None] + rng.uniform(0, math.tau) + 0.8 * np.sin(rng.integers(1, 4) * x[None, :] + rng.uniform(0, 6)))
        h += (1 - np.abs(wave)) ** 3 / math.hypot(kx, ky)
    h /= h.std()
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.11
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.11
    n = np.stack([-dx, -dy, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    px = np.ones((side, side, 4), np.float32)
    px[..., :3] = n * 0.5 + 0.5
    img = bpy.data.images.new(name, side, side, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def skeleton_of(path):
    """The joints of the skin in the glb at `path`, in order, and where
    each was bound."""
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    skin = doc["skins"][0]
    a = doc["accessors"][skin["inverseBindMatrices"]]
    v = doc["bufferViews"][a["bufferView"]]
    start = 20 + n + 8 + v.get("byteOffset", 0) + a.get("byteOffset", 0)
    binds = np.frombuffer(data, np.float32, a["count"] * 16, start).reshape(-1, 16)
    return [doc["nodes"][j]["name"] for j in skin["joints"]], binds


def under_it(rig):
    """Every point the coat goes over, and the joint that moves it most."""
    at, by = [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.vertex_groups or o.name.startswith("Ico"):
            continue
        names = [g.name for g in o.vertex_groups]
        for v in o.data.vertices:
            if v.groups:
                at.append(o.matrix_world @ v.co)
                by.append(names[max(v.groups, key=lambda g: g.weight).group])
    return np.array(at), np.array(by)


def coat(k, colour, people, out_dir):
    common.reset()
    name = "person_%02d" % k
    source = os.path.join(people, name + ".glb")
    bpy.ops.import_scene.gltf(filepath=source)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    rig.animation_data_clear()
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    at, by = under_it(rig)

    def joint(n):
        return rig.matrix_world @ rig.data.bones[n].head_local
    is_arm = np.array([n.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")) for n in by])
    is_head = np.array([n.startswith(("head", "neck", "hair")) for n in by])
    trunk = at[~is_arm & ~is_head]
    neck, head = joint("neck_01"), joint("head")
    shoulder = joint("upperarm_l").z
    hem = joint("thigh_l").z * 0.45 + joint("calf_l").z * 0.55
    centre = np.array([0.0, float(np.median(trunk[:, 1]))])
    parts = []
    # The body of it hangs from the shoulders and wherever it's widest
    # above, belling a little toward the hem.
    rows, last = [], None
    for z in np.arange(neck.z + 0.015, hem, -0.02):
        ring = hull_ring(trunk[np.abs(trunk[:, 2] - z) < 0.02], centre, EASE)
        if last is not None:
            hung = last - (0.0 if z < shoulder - 0.22 else 0.012)
            ring = np.maximum(ring, hung + (0.0022 if z < shoulder - 0.35 else 0.0)) if z < shoulder - 0.08 else ring
        if len(rows) > 2:
            ring = np.convolve(np.concatenate([ring[-2:], ring, ring[:2]]), [0.1, 0.2, 0.4, 0.2, 0.1], "valid")
        last = ring
        deep = max(0.0, (shoulder - 0.4 - z)) * 0.045
        row = []
        for j in range(ROUND):
            a = j / ROUND * math.tau
            # Folds run down it, deeper the lower.
            r = ring[j] + deep * (noise.noise(Vector((math.cos(a) * 3.1, math.sin(a) * 3.1, k * 7 + z * 0.6))) + 0.4 * math.sin(a * 9 + k))
            row.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z))
        rows.append(row)
    parts.append(closed_loft(rows, "trunk"))
    shoulders = at[~is_head]
    # Sleeves, full, gathered at the elbow and drawn in at the wrist.
    for side in ("l", "r"):
        a, e, w = joint("upperarm_" + side), joint("lowerarm_" + side), joint("hand_" + side)
        arm = at[np.array([n in ("upperarm_" + side, "lowerarm_" + side, "upperarm_twist_01_" + side, "lowerarm_twist_01_" + side) for n in by])]
        # From well in over the shoulder, so it's set into the trunk.
        root = a.lerp(joint("clavicle_" + side), 0.62) + Vector((0, 0, 0.012))
        rows, last = [], None
        steps = 32
        for i in range(steps + 1):
            s = -0.45 + i / steps * 2.45
            if s < 0:
                p, along = a.lerp(root, s / -0.45), (a - root).normalized().lerp((e - a).normalized(), 0.5 + s / 0.9)
            elif s < 1:
                p, along = a.lerp(e, s), (e - a).normalized().lerp((w - e).normalized(), max(0.0, s - 0.6))
            else:
                p, along = e.lerp(w, (s - 1) * 1.02), (e - a).normalized().lerp((w - e).normalized(), min(1.0, 0.4 + (s - 1) * 2))
            along.normalize()
            across = along.cross(Vector((0, 1, 0))).normalized()
            other = along.cross(across)
            over = arm if s > 0.05 else shoulders
            off = over - np.array(p)
            near = off[np.abs(off @ np.array(along)) < 0.022]
            near = near[np.linalg.norm(near, axis=1) < 0.12]
            ease = EASE * (0.85 if s < 1.8 else 0.55)
            flat = np.stack([near @ np.array(across), near @ np.array(other)], axis=1) if len(near) else np.zeros((0, 2))
            ring = np.clip(hull_ring(flat, np.zeros(2), ease, 24), 0.05 if s > 1.7 else 0.056, 0.105)
            if s < 0:
                ring = np.minimum(ring, 0.088)
            if last is not None:
                ring = ring * 0.5 + last * 0.5
            last = ring
            row = []
            for j in range(24):
                t = j / 24 * math.tau
                crease = 0.005 * math.sin(i * 1.9 + 1.7 * math.sin(t + k)) * math.exp(-((s - 1.05) / 0.3) ** 2) + 0.003 * math.sin(i * 2.3 + math.sin(t * 2)) * (1 if s > 1.5 else 0.3)
                row.append(p + (across * math.cos(t) + other * math.sin(t)) * (ring[j] + crease))
            rows.append(row)
        parts.append(closed_loft(rows, "sleeve_" + side))
    # The hood, up over the hair, standing off the back of the neck.
    skull = at[is_head & (at[:, 2] > neck.z - 0.02)]
    top = skull[:, 2].max()
    face = skull[np.abs(skull[:, 2] - (head.z + 0.05)) < 0.03][:, 1].min()
    hood_centre = np.array([0.0, float((skull[:, 1].min() + skull[:, 1].max()) / 2)])
    rows, z, last = [], neck.z - 0.07, None
    levels = list(np.arange(neck.z - 0.07, top + 0.004, 0.018)) + [top + 0.012, top + 0.022, top + 0.028]
    for z in levels:
        near = skull[np.abs(skull[:, 2] - min(z, top - 0.012)) < 0.022]
        c = hood_centre
        ring = hull_ring(near, c, 0.026) if len(near) else np.full(ROUND, 0.09)
        ring = np.maximum(ring, 0.088)
        over = max(0.0, z - (top - 0.012))
        if over > 0:
            ring = ring * math.sqrt(max(0.05, 1 - (over / 0.041) ** 2))
        elif z < head.z + 0.02:
            # Below the jaw it drapes to the shoulders.
            ring = np.maximum(ring, 0.105 + 0.03 * (head.z + 0.02 - z) / 0.12)
        row = []
        for j in range(ROUND):
            a = j / ROUND * math.tau
            r = ring[j] + 0.006 * noise.noise(Vector((math.cos(a) * 2.4, math.sin(a) * 2.4, z * 14 + k)))
            back = max(0.0, math.sin(a))
            r += 0.02 * back * math.exp(-((z - head.z - 0.02) / 0.07) ** 2)
            # Its brim stands out over the brow.
            brow = max(0.0, -math.sin(a)) ** 4
            r += 0.022 * brow * (1 if z > head.z + 0.08 else 0)
            row.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z))
        rows.append(row)
    parts.append(closed_loft(rows, "hood"))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    made = parts[0]
    made.name = "raincoat"
    whole = made.modifiers.new("whole", "REMESH")
    whole.mode, whole.voxel_size = "VOXEL", GRAIN
    ease = made.modifiers.new("ease", "SMOOTH")
    ease.factor, ease.iterations = 0.5, 5
    seen = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(made.evaluated_get(seen))
    made.modifiers.clear()
    made.data = mesh
    # Opened at the hem, the cuffs and the face.
    grid = bmesh.new()
    grid.from_mesh(mesh)
    low = min(v.co.z for v in grid.verts)
    mouth = Vector((0, face, head.z + 0.065))
    gone = []
    for f in grid.faces:
        c = f.calc_center_median()
        if c.z < low + 0.02 and f.normal.z < -0.3:
            gone.append(f)
            continue
        hit = False
        for side in ("l", "r"):
            e, w = joint("lowerarm_" + side), joint("hand_" + side)
            d = (w - e).normalized()
            if (c - w).dot(d) > -0.004 and (c - w).length < 0.13:
                hit = True
        dx, dz = (c.x - mouth.x) / 0.082, (c.z - mouth.z) / (0.118 if c.z > mouth.z else 0.128)
        if c.y < head.y - 0.02 and c.y < face + 0.075 and dx * dx + dz * dz < 1:
            hit = True
        if hit:
            gone.append(f)
    bmesh.ops.delete(grid, geom=gone, context="FACES")
    # The openings' edges evened out, then turned in as a hem is.
    for _ in range(6):
        edge = [v for v in grid.verts if v.is_boundary]
        to = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(1 for e in v.link_edges if e.is_boundary)) for v in edge}
        for v, p in to.items():
            v.co = v.co.lerp(p, 0.5)
    grid.to_mesh(mesh)
    grid.free()
    fewer = made.modifiers.new("fewer", "DECIMATE")
    fewer.ratio = min(1.0, 7000 / max(1, len(mesh.vertices)))
    thick = made.modifiers.new("thick", "SOLIDIFY")
    thick.thickness, thick.offset = 0.004, -1.0
    seen = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(made.evaluated_get(seen))
    made.modifiers.clear()
    made.data = mesh
    mesh.materials.clear()
    normal = crinkled("crinkle")
    cloth = common.material("rain_cloth", base=(*colour, 1), normal=normal, roughness=0.42)
    dark = common.material("rain_trim", base=(*[c * 0.45 for c in colour], 1), roughness=0.5)
    snap = common.material("rain_snap", base=(0.4, 0.4, 0.41, 1), roughness=0.3, metallic=1.0)
    mesh.materials.append(cloth)
    layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        n = poly.normal
        for li in poly.loop_indices:
            p = mesh.vertices[mesh.loops[li].vertex_index].co
            u = p.x if abs(n.y) > abs(n.x) else p.y
            layer.data[li].uv = (u / 0.55, p.z / 0.55)
    # A flap down the front with its snaps, and one over each pocket, laid
    # on the coat as it lies.
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices for p in mesh.polygons])

    def on(x, z, off):
        hit = tree.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return hit[0] + hit[1] * off if hit[0] is not None else None
    b = MeshBuilder()

    def flap(x0, x1, z0, z1, down, across):
        rows = []
        for i in range(down + 1):
            z = z0 + (z1 - z0) * i / down
            edge = [on(x0, z, 0.0005)] + [on(x0 + (x1 - x0) * j / across, z, 0.0055 if 0 < i < down else 0.001) for j in range(across + 1)] + [on(x1, z, 0.0005)]
            if any(p is None for p in edge):
                return
            rows.append(edge)
        strip(b, rows, cloth, lambda i, j: (j * 0.03, i * 0.05), flip=z1 > z0)
    front = neck.z - 0.075
    flap(-0.028, 0.028, front, low + 0.03, 40, 3)
    waist = joint("thigh_l").z + 0.02
    for s in (-1, 1):
        flap(s * 0.115 - 0.07, s * 0.115 + 0.07, waist, waist - 0.055, 3, 6)
    for i in range(6):
        p = on(0.012, front - 0.03 - (front - 0.03 - waist + 0.06) * i / 5, 0.0062)
        if p is not None:
            common.cylinder(b, p, 0.002, 0.0065, snap, sides=8, axis=(0, -1, 0))
    trims = b.build("raincoat_trim")
    bpy.ops.object.select_all(action="DESELECT")
    trims.select_set(True)
    made.select_set(True)
    bpy.context.view_layer.objects.active = made
    bpy.ops.object.join()
    # Every point of it moves as what's under it nearest does, evened out.
    keep = ~np.array([n.startswith(("hair", "hand", "thumb", "index", "middle", "ring", "pinky")) for n in by])
    from mathutils.kdtree import KDTree
    groups = weights_of(keep, at)
    tree = KDTree(len(at))
    for i in np.nonzero(keep)[0]:
        tree.insert(at[i], int(i))
    tree.balance()
    for n in rig.data.bones.keys():
        made.vertex_groups.new(name=n)
    total = []
    for v in made.data.vertices:
        mix = {}
        for p, i, d in tree.find_n(v.co, 12):
            for n, w in groups[i]:
                mix[n] = mix.get(n, 0.0) + w / (d + 0.02) ** 2
        if v.co.z > neck.z + 0.045:
            mix = {"head": 1.0}
        elif v.co.z > neck.z - 0.02 and "neck_01" in mix:
            up = (v.co.z - neck.z + 0.02) / 0.065
            whole = sum(mix.values())
            mix = {n: w / whole * (1 - up) for n, w in mix.items()}
            mix["head"] = mix.get("head", 0.0) + up
        total.append(mix)
    # Evened over its neighbours, so cloth between two legs shares both.
    near = [[] for _ in made.data.vertices]
    for e in made.data.edges:
        near[e.vertices[0]].append(e.vertices[1])
        near[e.vertices[1]].append(e.vertices[0])
    for m in total:
        s = sum(m.values())
        for n in m:
            m[n] /= s
    for _ in range(10):
        after = []
        for i, m in enumerate(total):
            mix = {n: w * 0.5 for n, w in m.items()}
            for q in near[i]:
                for n, w in total[q].items():
                    mix[n] = mix.get(n, 0.0) + 0.5 * w / len(near[i])
            after.append(mix if near[i] else m)
        total = after
    for i, m in enumerate(total):
        best = sorted(m.items(), key=lambda t: -t[1])[:4]
        s = sum(w for _, w in best)
        for n, w in best:
            made.vertex_groups[n].add([i], w / s, "REPLACE")
    made.parent = rig
    made.modifiers.new("Armature", "ARMATURE").object = rig
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o is not made]:
        bpy.data.objects.remove(o)
    rig.data.pose_position = "POSE"
    bpy.ops.object.select_all(action="DESELECT")
    made.select_set(True)
    rig.select_set(True)
    path = os.path.join(out_dir, "raincoat_%02d.glb" % k)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                              export_image_format="AUTO", export_animations=False)
    glb.patch(path, [])
    ours, theirs = skeleton_of(path), skeleton_of(source)
    assert ours[0] == theirs[0], "the coat's joints aren't in %s's order" % name
    print("COAT", k, len(made.data.vertices), "vertices, bound within %.5f of the wearer" % np.abs(ours[1] - theirs[1]).max(), os.path.getsize(path) >> 10, "KB")


def weights_of(keep, at):
    """What moves each point the coat goes over, as `under_it` lists them."""
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.vertex_groups or o.name.startswith(("Ico", "raincoat")):
            continue
        names = [g.name for g in o.vertex_groups]
        for v in o.data.vertices:
            if v.groups:
                out.append([(names[g.group], g.weight) for g in v.groups])
    assert len(out) == len(at)
    return out


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    people, out_dir, only = args[0], args[1], args[2:]
    os.makedirs(out_dir, exist_ok=True)
    for k, (first, second) in enumerate(UMBRELLAS):
        name = "umbrella_%d" % k
        if not only or name in only:
            umbrella(name, first, second, out_dir)
    for k, colour in COATS.items():
        if not only or "raincoat_%02d" % k in only:
            coat(k, colour, people, out_dir)


main()
