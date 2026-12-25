# Builds the cars that drive through `ww valley`: saloons, hatchbacks,
# estates, SUVs, vans and taxis. Each body is modelled as car modellers
# model them, a low cage of sections at the body's features smoothed by
# subdivision, its sill, shoulder, beltline and window edges creased so
# they stay crisp, its nose and tail closing as faces with rounded edges.
# Glass and black pillars are the cage's faces where the windows are;
# wheel arches are cut and lined. Lamps, grille, intakes, number plates
# and door seams are projected onto the finished surface so they follow
# it; mirrors, handles and the cabin's seats are bevelled shapes. The
# wheels, a tyre on a five-spoke alloy round a brake disc, are a model of
# their own so they can turn. Writes car_STYLE_PAINT.glb for each car,
# car_wheel.glb and cars.toml, listing each car with where its wheels go,
# into the folder given. Run it as
# `blender -b --python scripts/blender/cars.py -- OUTDIR`.
#
# Each car is built nose toward -y, its left toward +x, its middle at the
# origin and its wheels on the ground at z = 0: in the engine, facing +z
# with its left toward +x, as `drivers.fn` places them.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import MeshBuilder, obox, cylinder
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

WHEEL_R = 0.335

STYLES = {
    # Lengths in metres. `top` is the roofline, bonnet and boot, `belt` the
    # beltline under the windows, as (fraction of length from the nose,
    # height); `screen` and `back` where the windscreen and rear glass run
    # from and to, `pillar` the B pillar, `side` where the side glass runs.
    "saloon": dict(
        length=4.78, width=1.84, wheelbase=2.86, nose=0.94, clearance=0.14, tumble=0.78,
        top=[(0, 0.66), (0.06, 0.76), (0.15, 0.83), (0.28, 0.92), (0.43, 1.42), (0.52, 1.45), (0.63, 1.42),
             (0.8, 1.02), (0.93, 0.99), (1.0, 0.95)],
        belt=[(0, 0.64), (0.06, 0.74), (0.28, 0.9), (0.6, 0.95), (0.85, 0.98), (1.0, 0.93)],
        screen=(0.29, 0.43), back=(0.63, 0.8), pillar=0.535, side=(0.31, 0.71)),
    "hatch": dict(
        length=4.3, width=1.8, wheelbase=2.64, nose=0.84, clearance=0.14, tumble=0.79,
        top=[(0, 0.68), (0.06, 0.78), (0.15, 0.86), (0.27, 0.96), (0.43, 1.44), (0.52, 1.47), (0.82, 1.42),
             (0.96, 1.08), (1.0, 1.0)],
        belt=[(0, 0.66), (0.06, 0.76), (0.27, 0.93), (0.7, 1.0), (0.94, 1.03), (1.0, 0.98)],
        screen=(0.28, 0.43), back=(0.84, 0.965), pillar=0.55, side=(0.3, 0.8)),
    "estate": dict(
        length=4.86, width=1.85, wheelbase=2.88, nose=0.93, clearance=0.14, tumble=0.79,
        top=[(0, 0.66), (0.06, 0.76), (0.15, 0.83), (0.27, 0.93), (0.42, 1.44), (0.52, 1.48), (0.89, 1.44),
             (0.975, 1.2), (1.0, 1.0)],
        belt=[(0, 0.64), (0.06, 0.74), (0.27, 0.9), (0.7, 0.98), (0.95, 1.0), (1.0, 0.96)],
        screen=(0.28, 0.42), back=(0.9, 0.98), pillar=0.52, side=(0.3, 0.88)),
    "suv": dict(
        length=4.7, width=1.9, wheelbase=2.82, nose=0.92, clearance=0.2, tumble=0.82,
        top=[(0, 0.88), (0.06, 0.98), (0.15, 1.04), (0.28, 1.13), (0.41, 1.66), (0.52, 1.7), (0.87, 1.68),
             (0.97, 1.42), (1.0, 1.12)],
        belt=[(0, 0.86), (0.06, 0.96), (0.28, 1.09), (0.7, 1.15), (0.95, 1.17), (1.0, 1.1)],
        screen=(0.29, 0.41), back=(0.88, 0.975), pillar=0.53, side=(0.3, 0.87)),
    "van": dict(
        length=5.1, width=1.95, wheelbase=3.2, nose=0.78, clearance=0.18, tumble=0.92,
        top=[(0, 0.9), (0.05, 1.0), (0.1, 1.09), (0.16, 1.18), (0.28, 1.92), (0.36, 1.98), (0.98, 1.97),
             (1.0, 1.92)],
        belt=[(0, 0.88), (0.05, 0.98), (0.16, 1.14), (0.5, 1.16), (1.0, 1.16)],
        screen=(0.165, 0.29), back=(2.0, 2.0), pillar=0.34, side=(0.18, 0.43)),
}

PAINTS = {
    "silver": ((0.6, 0.61, 0.62, 1), 0.9, 0.3),
    "black": ((0.015, 0.015, 0.017, 1), 0.4, 0.16),
    "white": ((0.82, 0.82, 0.8, 1), 0.0, 0.18),
    "navy": ((0.025, 0.05, 0.13, 1), 0.7, 0.24),
    "red": ((0.42, 0.025, 0.025, 1), 0.3, 0.2),
    "graphite": ((0.1, 0.105, 0.11, 1), 0.85, 0.28),
    "champagne": ((0.5, 0.43, 0.32, 1), 0.85, 0.28),
    "green": ((0.04, 0.11, 0.07, 1), 0.6, 0.24),
    "yellow": ((0.85, 0.55, 0.03, 1), 0.1, 0.2),
}

CARS = [("saloon", "silver"), ("saloon", "black"), ("hatch", "red"), ("hatch", "white"), ("estate", "navy"),
        ("estate", "champagne"), ("suv", "graphite"), ("suv", "white"), ("van", "white"), ("saloon", "yellow"),
        ("hatch", "green"), ("suv", "black")]

# The cage's cross-section, points from the floor's middle round the side to
# the roof's middle; which of them run creased along the body: the sill,
# the shoulder's line and the beltline.
SECTION = 11
CREASED = {2: 0.7, 4: 0.9, 5: 1.0}
# The section's strips: the black seal under the side glass, the side
# glass, and the roof's edge over the windscreen and rear glass.
SEAL, GLASS_LOW, GLASS_HIGH, ROOF_EDGE, ROOF_SIDE, ROOF_MID = 5, 6, 7, 8, 9, 10


def pchip(points, x):
    """The monotone cubic through `points`, (x, y) by x, at x: smooth, and
    never overshooting a flat stretch the way a spline would."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1])
            w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1])
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = max(k for k in range(n - 1) if xs[k] <= x)
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1
    h10 = t ** 3 - 2 * t ** 2 + t
    h01 = -2 * t ** 3 + 3 * t ** 2
    h11 = t ** 3 - t ** 2
    return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Body:
    """A style's shape at any point along it, `f` from 0 at the nose to 1
    at the tail."""

    def __init__(self, st):
        self.st = st
        self.L = st["length"]
        self.half = st["width"] / 2
        self.front_axle = st["nose"] / self.L
        self.rear_axle = (st["nose"] + st["wheelbase"]) / self.L

    def y(self, f):
        return -self.L / 2 + f * self.L

    def top(self, f):
        return pchip(self.st["top"], f)

    def belt(self, f):
        return min(pchip(self.st["belt"], f), self.top(f) - 0.02)

    def bottom(self, f):
        # Up under the overhangs, as bumpers sweep up; low between the
        # wheels.
        c = self.st["clearance"]
        return c + 0.13 * (1 - smooth(f / 0.14)) + 0.15 * (1 - smooth((1 - f) / 0.12))

    def width(self, f):
        # Narrower at the nose and tail, so the corners round off in plan;
        # a little fuller over the wheels.
        nose = smooth(f / 0.12)
        tail = smooth((1 - f) / 0.1)
        arches = sum(math.exp(-((f - a) / 0.06) ** 2) for a in (self.front_axle, self.rear_axle))
        return self.half * (0.86 + 0.14 * nose) * (0.9 + 0.1 * tail) * (0.985 + 0.015 * min(arches, 1))

    def cabin(self, f):
        st = self.st
        return 1.0 if st["screen"][0] <= f <= st["back"][1] else 0.0

    def section(self, f):
        """The cage's cross-section's half at `f`, `SECTION` points as
        (x, z)."""
        zb = self.bottom(f)
        zt = self.top(f)
        zl = self.belt(f)
        w = self.width(f)
        c = self.cabin(f)
        pts = [(0.0, zb - 0.02), (0.8 * w, zb - 0.01), (0.965 * w, zb + 0.09), (w, zb + (zl - zb) * 0.42),
               (w, zl - 0.075), (0.955 * w, zl)]
        # Over the beltline: the side glass leaning in to the roof's edge
        # on the cabin, the bonnet's or boot's deck crowning to the middle
        # elsewhere.
        roof = w * self.st["tumble"]
        if c > 0:
            span = zt - zl
            pts += [(0.935 * w, zl + min(0.03, span * 0.1)), (roof + (0.935 * w - roof) * 0.25, zt - span * 0.22),
                    (roof, zt - 0.035), (roof * 0.6, zt - 0.006), (0.0, zt)]
        else:
            deck = max(zt, zl + 0.01)
            pts += [(0.9 * w, zl + (deck - zl) * 0.5), (0.72 * w, deck - 0.004), (0.5 * w, deck + 0.004),
                    (0.25 * w, deck + 0.009), (0.0, deck + 0.012)]
        return pts


def stations(body):
    """Where the cage's sections are cut: at each feature (the glass's ends,
    the pillars, the axles) and evenly between them."""
    st = body.st
    fs = {0.0, 0.03, 0.08, 1.0, 0.97, 0.92}
    for e in (st["screen"][0], st["screen"][1], st["back"][0], st["back"][1], st["side"][0], st["side"][1]):
        if 0 < e < 1:
            fs.add(round(e, 4))
    for d in (-0.015, 0.015):
        fs.add(round(st["pillar"] + d, 4))
    for a in (body.front_axle, body.rear_axle):
        for d in (-0.08, 0.0, 0.08):
            fs.add(round(a + d, 4))
    fs = sorted(fs)
    # Nowhere more than a tenth of the length between sections.
    filled = []
    for a, b in zip(fs, fs[1:]):
        filled.append(a)
        n = int((b - a) / 0.1)
        for k in range(1, n + 1):
            filled.append(a + (b - a) * k / (n + 1))
    filled.append(fs[-1])
    # Sections closer than a centimetre's fraction merge.
    out = []
    for f in filled:
        if not out or f - out[-1] > 0.006:
            out.append(f)
    return out


def apply_modifier(ob, mod):
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_body(body, paint, m):
    b = MeshBuilder()
    fs = stations(body)
    st = body.st
    count = 2 * SECTION - 2
    rings = []
    for f in fs:
        sec = body.section(f)
        y = body.y(f)
        left = [(x, y, z) for x, z in sec]
        right = [(-x, y, z) for x, z in reversed(sec[1:-1])]
        rings.append(b.add(left + right))

    def row_of(k):
        return k if k < SECTION - 1 else count - 1 - k

    glass = set()
    for i in range(len(fs) - 1):
        f = (fs[i] + fs[i + 1]) / 2
        for k in range(count):
            k2 = (k + 1) % count
            row = row_of(k)
            mat = paint
            if row == 0:
                mat = m["under"]
            elif body.cabin(f) > 0:
                in_side = st["side"][0] < f < st["side"][1]
                in_screen = st["screen"][0] < f < st["screen"][1]
                in_back = st["back"][0] < f < st["back"][1]
                if row == SEAL and in_side:
                    mat = m["trim"]
                elif row in (GLASS_LOW, GLASS_HIGH) and in_side:
                    mat = m["trim"] if abs(f - st["pillar"]) < 0.016 else m["glass"]
                elif row in (GLASS_LOW, GLASS_HIGH) and (in_screen or in_back):
                    # The A and C pillars, black where they meet the glass.
                    mat = m["trim"] if row == GLASS_HIGH else paint
                elif row in (ROOF_SIDE, ROOF_MID) and (in_screen or in_back):
                    mat = m["glass"]
                elif row == ROOF_EDGE and (in_screen or in_back):
                    mat = m["trim"]
            a, c = rings[i] + k, rings[i + 1] + k
            a2, c2 = rings[i] + k2, rings[i + 1] + k2
            if mat is m["glass"]:
                glass.add(len(b.faces))
            uv = [(fs[i] * body.L, k * 0.1), (fs[i + 1] * body.L, k * 0.1), (fs[i + 1] * body.L, k2 * 0.1),
                  (fs[i] * body.L, k2 * 0.1)]
            # Wound so the faces look outward.
            b.face([a, c, c2, a2], uv, mat)
    # The nose and tail closed: an inner ring drawn in, then a fan to the
    # middle, so smoothing leaves a face with rounded edges.
    for ring, flip, out in ((rings[0], False, -1), (rings[-1], True, 1)):
        pts = [Vector(b.verts[ring + k]) for k in range(count)]
        centre = sum(pts, Vector()) / count
        inner = b.add([tuple(centre + (p - centre) * 0.62 + Vector((0, out * 0.018, 0))) for p in pts])
        mid = b.add([tuple(centre + Vector((0, out * 0.024, 0)))])
        for k in range(count):
            k2 = (k + 1) % count
            q = [ring + k, ring + k2, inner + k2, inner + k]
            t = [mid, inner + k, inner + k2]
            if flip:
                q.reverse()
                t.reverse()
            b.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], paint)
            b.face(t, [(0.5, 0.5), (0, 0), (1, 0)], paint)
    ob = b.build("body")
    me = ob.data
    # Creases along the body's lines and round every window's edge.
    crease = me.attributes.new("crease_edge", "FLOAT", "EDGE")
    edge_of = {}
    for e in me.edges:
        edge_of[tuple(sorted(e.vertices))] = e.index
    for i in range(len(fs) - 1):
        for k, amount in CREASED.items():
            for kk in (k, count - k):
                e = edge_of.get(tuple(sorted((rings[i] + kk, rings[i + 1] + kk))))
                if e is not None:
                    crease.data[e].value = amount
    for poly in me.polygons:
        if poly.index in glass:
            for ek in poly.edge_keys:
                e = edge_of.get(tuple(sorted(ek)))
                if e is not None:
                    crease.data[e].value = 1.0
    sub = ob.modifiers.new("smooth", "SUBSURF")
    sub.levels = 3
    sub.render_levels = 3
    apply_modifier(ob, sub)
    # Wheel arches cut out, as round as the tyre with room to turn: the
    # shell's faces inside each arch's circle go, the liner covering the
    # edge left.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    reach = WHEEL_R + 0.06
    doomed = []
    for face in bm.faces:
        c = face.calc_center_median()
        for f in (body.front_axle, body.rear_axle):
            if math.hypot(c.y - body.y(f), c.z - WHEEL_R) < reach and abs(c.x) > body.half * 0.3:
                doomed.append(face)
                break
    bmesh.ops.delete(bm, geom=doomed, context="FACES")
    # The cut's ragged edge drawn onto the arch's circle.
    for v in bm.verts:
        if not v.is_boundary:
            continue
        for f in (body.front_axle, body.rear_axle):
            dy = v.co.y - body.y(f)
            dz = v.co.z - WHEEL_R
            d = math.hypot(dy, dz)
            if d < reach + 0.06 and d > 1e-6 and v.co.z > body.bottom(f) - 0.01:
                v.co.y = body.y(f) + dy / d * reach
                v.co.z = WHEEL_R + dz / d * reach
    bm.to_mesh(ob.data)
    bm.free()
    for poly in ob.data.polygons:
        poly.use_smooth = True
    return ob


class Surface:
    """The finished body's surface, for what's projected onto it."""

    def __init__(self, ob):
        dg = bpy.context.evaluated_depsgraph_get()
        self.bvh = BVHTree.FromObject(ob, dg)

    def hit(self, origin, direction):
        loc, normal, _, _ = self.bvh.ray_cast(Vector(origin), Vector(direction).normalized(), 20.0)
        return (loc, normal) if loc is not None else (None, None)


def patch(b, surface, centre, size, axis, mat, offset, rounding=0.35, slant=0.0, n=12):
    """A patch of `size` (across, up) round `centre`, its corners rounded
    by `rounding`, projected onto `surface` along `axis` and lifted off it
    by `offset`: a lamp's lens, a grille or a plate following the body."""
    axis = Vector(axis).normalized()
    up = Vector((0, 0, 1))
    across = up.cross(axis).normalized()
    grid = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            u = i / n * 2 - 1
            v = j / n * 2 - 1
            # Squared off toward a superellipse, `rounding` softening the
            # corners.
            r = max(abs(u), abs(v))
            if r > 1e-6:
                p = 2 + 10 * (1 - rounding)
                k = (abs(u) ** p + abs(v) ** p) ** (1 / p)
                u, v = u * r / k, v * r / k
            o = Vector(centre) + across * (u * size[0] / 2) + up * (v * size[1] / 2 + slant * u)
            loc, normal = surface.hit(o - axis * 3.0, axis)
            row.append(None if loc is None else tuple(loc + normal * offset))
        grid.append(row)
    for j in range(n):
        for i in range(n):
            q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            if any(p is None for p in q):
                continue
            s = b.add(q)
            b.face([s, s + 1, s + 2, s + 3] if axis.y < 0 or axis.x > 0 else [s, s + 3, s + 2, s + 1],
                   [(i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n)], mat)


def rounded(name, centre, size, mat, rot=(0, 0, 0), bevel=0.35):
    """A bevelled box: a mirror's housing, a handle, a seat."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True, rotation=True, location=True)
    mod = ob.modifiers.new("round", "BEVEL")
    mod.width = min(size) * bevel
    mod.segments = 4
    apply_modifier(ob, mod)
    ob.data.materials.append(mat)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    return ob


def details(body, body_ob, paint, m):
    st = body.st
    half = body.half
    surface = Surface(body_ob)
    b = MeshBuilder()
    objects = []
    nose_y = body.y(0.0) - 1.0
    tail_y = body.y(1.0) + 1.0
    front = (0, 1, 0)
    back = (0, -1, 0)
    lamp_z = body.belt(0.04) - 0.06
    for side in (1, -1):
        # Headlamps: a dark housing, a lit projector and a running light
        # sweeping along its top, swept back as they wrap the corner.
        hx = side * half * 0.6
        patch(b, surface, (hx, nose_y, lamp_z), (0.4, 0.11), front, m["lamp_case"], 0.003, 0.5, -side * 0.03)
        patch(b, surface, (hx + side * 0.06, nose_y, lamp_z - 0.008), (0.13, 0.065), front, m["head"], 0.005, 0.95)
        patch(b, surface, (hx - side * 0.08, nose_y, lamp_z - 0.008), (0.1, 0.06), front, m["head"], 0.005, 0.95)
        patch(b, surface, (hx, nose_y, lamp_z + 0.035), (0.37, 0.016), front, m["drl"], 0.006, 0.2,
              -side * 0.03)
        # Tail lamps along the boot's edge.
        tz = body.belt(0.98) - 0.07
        tx = side * half * 0.62
        patch(b, surface, (tx, tail_y, tz), (0.5, 0.1), back, m["tail"], 0.004, 0.4, side * 0.02)
        patch(b, surface, (tx, tail_y, tz - 0.032), (0.42, 0.018), back, m["indicator"], 0.006, 0.2,
              side * 0.02)
        # A seam down each door's edge, projected from the side.
        doors = [st["side"][0] + 0.004, st["pillar"]]
        if st is not STYLES["van"]:
            doors.append(min(st["side"][1] - 0.03, body.rear_axle - 0.075))
        for k, fd in enumerate(doors):
            yd = body.y(fd)
            z0 = body.bottom(fd) + 0.1
            z1 = body.belt(fd) - 0.012
            patch(b, surface, (side * 3.0, yd, (z0 + z1) / 2), (0.006, z1 - z0), (-side, 0, 0), m["seam"],
                  0.0012, 0.0, 0.0, 6)
            if k < len(doors) - 1:
                fh = fd + 0.6 * (doors[k + 1] - fd)
                zh = body.belt(fh) - 0.1
                loc, normal = surface.hit((side * 3.0, body.y(fh), zh), (-side, 0, 0))
                if loc is not None:
                    objects.append(rounded("handle", tuple(loc + normal * 0.012), (0.03, 0.15, 0.028),
                                           m["chrome"]))
        # A mirror off the door at the windscreen's foot.
        fm = st["screen"][0] + 0.035
        zm = body.belt(fm) + 0.08
        loc, normal = surface.hit((side * 3.0, body.y(fm), body.belt(fm) - 0.02), (-side, 0, 0))
        if loc is not None:
            mx = loc.x + side * 0.12
            objects.append(rounded("mirror", (mx, loc.y + 0.02, zm), (0.19, 0.09, 0.11), paint))
            objects.append(rounded("mirror_glass", (mx, loc.y + 0.066, zm), (0.16, 0.01, 0.085), m["chrome"],
                                   bevel=0.4))
            objects.append(rounded("mirror_arm", (loc.x + side * 0.03, loc.y + 0.02, zm - 0.05),
                                   (0.08, 0.04, 0.03), m["trim"]))
    # The grille between the lamps, an intake below it, the plates.
    gz = lamp_z - 0.09
    patch(b, surface, (0, nose_y, gz), (half * 0.95, 0.15), front, m["grille"], 0.003, 0.4)
    for i in range(5):
        patch(b, surface, (0, nose_y, gz - 0.06 + i * 0.03), (half * 0.9, 0.006), front, m["chrome"], 0.005, 0.0,
              0.0, 8)
    iz = body.bottom(0.0) + 0.1
    patch(b, surface, (0, nose_y, iz), (half * 1.25, 0.09), front, m["grille"], 0.003, 0.6)
    patch(b, surface, (0, nose_y, iz + 0.11), (0.52, 0.11), front, m["plate"], 0.006, 0.15)
    patch(b, surface, (0, tail_y, body.belt(0.98) - 0.24), (0.52, 0.11), back, m["plate"], 0.006, 0.15)
    patch(b, surface, (0, tail_y, body.bottom(1.0) + 0.07), (half * 1.5, 0.08), back, m["under"], 0.003, 0.5)
    ex = half * 0.55
    loc, normal = surface.hit((ex, tail_y, body.bottom(1.0) + 0.06), back)
    if loc is not None:
        cylinder(b, tuple(loc + Vector((0, -0.05, 0))), 0.12, 0.035, m["chrome"], sides=16, axis=(0, 1, 0))
    # Liners round the tops of the arches.
    for f in (body.front_axle, body.rear_axle):
        y = body.y(f)
        for side in (1, -1):
            ring = []
            for i in range(33):
                a = math.pi * i / 32
                ring.append((y + math.cos(a) * (WHEEL_R + 0.06), WHEEL_R + math.sin(a) * (WHEEL_R + 0.06)))
            x_out = side * body.width(f) * 0.995
            x_in = side * body.width(f) * 0.62
            s0 = b.add([(x_in, yy, zz) for yy, zz in ring])
            s1 = b.add([(x_out, yy, zz) for yy, zz in ring])
            for i in range(32):
                idx = [s0 + i, s1 + i, s1 + i + 1, s0 + i + 1] if side > 0 else [s0 + i, s0 + i + 1, s1 + i + 1,
                                                                                  s1 + i]
                b.face(idx, [(0, 0), (1, 0), (1, 1), (0, 1)], m["under"])
    # The cabin: a dashboard, seats in rows and a steering wheel on the
    # left-hand drive's side.
    floor = body.bottom(0.5) + 0.1
    dash_f = st["screen"][1] - 0.01
    dash_z = body.belt(0.4)
    objects.append(rounded("dash", (0, body.y(dash_f) + 0.15, dash_z - 0.08), (half * 1.7, 0.4, 0.16),
                           m["cabin"]))
    rows = [st["pillar"] - 0.045, st["pillar"] + 0.15] if st is not STYLES["van"] else [st["pillar"] - 0.03]
    for k, fr in enumerate(rows):
        yr = body.y(fr)
        for side in (1, -1) if k == 0 else (0,):
            w = 0.5 if k == 0 else half * 1.6
            x = side * half * 0.42
            objects.append(rounded("seat", (x, yr, floor + 0.2), (w, 0.5, 0.14), m["seat"]))
            objects.append(rounded("seat_back", (x, yr + 0.27, floor + 0.55), (w * 0.95, 0.13, 0.62), m["seat"],
                                   (-0.22, 0, 0)))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.018,
                                     location=(half * 0.42, body.y(dash_f) + 0.38, dash_z + 0.03),
                                     rotation=(math.pi / 2 - 0.4, 0, 0))
    wheel_ob = bpy.context.active_object
    wheel_ob.data.materials.append(m["cabin"])
    objects.append(wheel_ob)
    objects.append(b.build("details"))
    return objects


def wheel(m, out_dir):
    """A tyre on a five-spoke alloy round its brake disc, its axle along x,
    its face out toward +x, its middle at the origin."""
    b = MeshBuilder()
    r = WHEEL_R
    width = 0.225
    prof = [(-width / 2 + 0.02, r * 0.66), (-width / 2, r * 0.75), (-width / 2 + 0.004, r * 0.93),
            (-width / 2 + 0.03, r * 0.995), (0, r), (width / 2 - 0.03, r * 0.995), (width / 2 - 0.004, r * 0.93),
            (width / 2, r * 0.75), (width / 2 - 0.02, r * 0.66)]
    n = 72
    rings = []
    for x, rr in prof:
        rings.append(b.add([(x, rr * math.cos(math.tau * i / n), rr * math.sin(math.tau * i / n)) for i in range(n)]))
    for j in range(len(prof) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            b.face([rings[j] + i, rings[j] + i2, rings[j + 1] + i2, rings[j + 1] + i],
                   [(i / n * 6, j * 0.1), ((i + 1) / n * 6, j * 0.1), ((i + 1) / n * 6, (j + 1) * 0.1),
                    (i / n * 6, (j + 1) * 0.1)], m["tyre"])
    face_x = width / 2 - 0.035
    cylinder(b, (-width / 2 + 0.02, 0, 0), width - 0.04, r * 0.66, m["rim"], sides=56, caps=False, axis=(1, 0, 0))
    cylinder(b, (face_x, 0, 0), 0.014, r * 0.68, m["rim"], sides=56, top_radius=r * 0.6, caps=False, axis=(1, 0, 0))
    cylinder(b, (face_x - 0.075, 0, 0), 0.026, r * 0.52, m["disc"], sides=48, axis=(1, 0, 0))
    obox(b, (face_x - 0.055, 0, r * 0.42), (0.05, 0.15, 0.09), m["calliper"])
    for k in range(5):
        for d in (-0.075, 0.075):
            a = math.tau * k / 5 + d
            mid = r * 0.37
            c = (face_x - 0.006, mid * math.cos(a), mid * math.sin(a))
            obox(b, c, (0.032, 0.048, r * 0.5), m["rim"], Matrix.Rotation(a - math.pi / 2, 3, "X"))
    cylinder(b, (face_x - 0.02, 0, 0), 0.036, 0.078, m["rim"], sides=24, axis=(1, 0, 0))
    cylinder(b, (face_x + 0.014, 0, 0), 0.006, 0.032, m["chrome"], sides=16, axis=(1, 0, 0))
    ob = b.build("wheel")
    common.export(os.path.join(out_dir, "car_wheel.glb"), [], [ob])


def lamp(name, colour, strength):
    mat = common.material(name, base=(colour[0], colour[1], colour[2], 1), roughness=0.15)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (colour[0], colour[1], colour[2], 1)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def materials():
    m = {
        "under": common.material("car_under", base=(0.02, 0.02, 0.02, 1), roughness=0.85),
        "trim": common.material("car_trim", base=(0.012, 0.012, 0.014, 1), roughness=0.3),
        "seam": common.material("car_seam", base=(0.004, 0.004, 0.004, 1), roughness=0.9),
        "chrome": common.material("car_chrome", base=(0.9, 0.9, 0.9, 1), metallic=1.0, roughness=0.1),
        "grille": common.material("car_grille", base=(0.012, 0.012, 0.014, 1), roughness=0.45, metallic=0.3),
        "plate": common.material("car_plate", base=(0.85, 0.85, 0.82, 1), roughness=0.4),
        "lamp_case": common.material("car_lamp_case", base=(0.06, 0.06, 0.065, 1), metallic=0.9, roughness=0.15),
        "cabin": common.material("car_cabin", base=(0.03, 0.03, 0.032, 1), roughness=0.7),
        "seat": common.material("car_seat", base=(0.05, 0.045, 0.04, 1), roughness=0.85),
        "tyre": common.material("car_tyre", base=(0.025, 0.025, 0.025, 1), roughness=0.82),
        "rim": common.material("car_rim", base=(0.62, 0.63, 0.65, 1), metallic=1.0, roughness=0.26),
        "disc": common.material("car_disc", base=(0.3, 0.3, 0.3, 1), metallic=1.0, roughness=0.5),
        "calliper": common.material("car_calliper", base=(0.05, 0.05, 0.05, 1), roughness=0.5),
        "head": lamp("car_headlamp", (1.0, 0.96, 0.88), 18.0),
        "drl": lamp("car_running_light", (0.9, 0.94, 1.0), 10.0),
        "tail": lamp("car_tail_lamp", (0.75, 0.01, 0.01), 6.0),
        "indicator": lamp("car_indicator", (0.9, 0.35, 0.02), 1.0),
    }
    glass = common.material("car_glass", base=(0.06, 0.07, 0.08, 1), roughness=0.03)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.55
    m["glass"] = glass
    return m


def build_car(style, paint_name, out_dir):
    common.reset()
    m = materials()
    colour, metal, rough = PAINTS[paint_name]
    paint = common.material("car_paint_" + paint_name, base=colour, metallic=metal, roughness=rough)
    body = Body(STYLES[style])
    body_ob = build_body(body, paint, m)
    parts = [body_ob] + details(body, body_ob, paint, m)
    if style == "saloon" and paint_name == "yellow":
        parts.append(rounded("sign", (0, body.y(0.53), body.top(0.53) + 0.07), (0.6, 0.18, 0.13),
                             lamp("car_taxi_sign", (1, 0.85, 0.4), 3.0)))
    if style in ("estate", "suv"):
        for side in (1, -1):
            x = side * body.width(0.65) * STYLES[style]["tumble"] * 0.82
            parts.append(rounded("rail", (x, body.y(0.66), body.top(0.66) + 0.035), (0.035, body.L * 0.4, 0.03),
                                 m["trim"]))
    name = "car_%s_%s.glb" % (style, paint_name)
    common.export(os.path.join(out_dir, name), [("glass", "two")], parts)
    return name, body


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    only = sys.argv[sys.argv.index("--") + 2:]
    os.makedirs(out_dir, exist_ok=True)
    lines = ["# The cars scripts/blender/cars.py made, and where each one's wheels go.", ""]
    for style, paint in CARS:
        if only and style not in only:
            continue
        name, body = build_car(style, paint, out_dir)
        track = body.half - 0.11
        corners = []
        # Front left, front right, rear left, rear right, in the engine's
        # frame: x left, z forward.
        for f in (body.front_axle, body.rear_axle):
            z = -body.y(f)
            corners.append((round(track, 3), WHEEL_R, round(z, 3)))
            corners.append((round(-track, 3), WHEEL_R, round(z, 3)))
        lines += ["[[car]]", 'model = "%s"' % name,
                  "corners = [%s]" % ", ".join("[%s, %s, %s]" % c for c in corners),
                  "radius = %s" % WHEEL_R, ""]
        print("CAR", name)
    common.reset()
    wheel(materials(), out_dir)
    if not only:
        open(os.path.join(out_dir, "cars.toml"), "w", newline="\n").write("\n".join(lines))


main()
