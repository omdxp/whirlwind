# The town's houses, built from walls with real openings in them: tall
# narrow townhouses with shops under and tiled roofs over, as line the
# river and the square; the town hall and its clock tower; and the
# suburbs' timber houses with their porches, dormers and garages. Each is
# built round a frame of its own, its front along x facing -y, its ground
# at z = 0, into a builder that carries it to where it stands.
import math

import bpy
import common
from common import box, cylinder, obox
from mathutils import Matrix, Vector

M = {}


class Moved:
    """Builder `b` with every point carried by matrix `m` first."""

    def __init__(self, b, m):
        self.b = b
        self.m = m

    def add(self, points):
        return self.b.add([tuple(self.m @ Vector(p)) for p in points])

    def face(self, idx, uvs, mat):
        self.b.face(idx, uvs, mat)

    @property
    def verts(self):
        return self.b.verts


def materials():
    """Every material the houses are made of, made once in the scene."""
    sm = common.surface_material
    plain = common.material
    # Damp and moss come over plaster and stone, or it's come away from the
    # brick behind; moss gathers on roofs, and old boards show their wood.
    worn, rises, patterned = common.worn_material, common.RISES, common.PATTERNED
    M["mossed"] = common.ground_material("mossed_plaster", "worn_mossy_plasterwall", wanted=(0.21, 0.195, 0.155), roughness=0.95)
    M["bared"] = common.ground_material("bared_brick", "castle_brick_07", wanted=(0.25, 0.125, 0.075), roughness=0.95)
    M["moss"] = common.ground_material("roof_moss", "Ground037", wanted=(0.075, 0.085, 0.03), roughness=1.0)
    M["bared_wood"] = common.ground_material("bared_wood", "weathered_brown_planks", wanted=(0.2, 0.15, 0.11), roughness=0.95)
    M["walls"] = [worn("stucco_%s" % n, asset, M[over], rises, wanted=c, roughness=0.93) for n, asset, over, c in (
        ("ochre", "yellow_plaster", "bared", (0.5, 0.33, 0.13)), ("rose", "red_plaster_weathered", "mossed", (0.45, 0.24, 0.17)),
        ("cream", "painted_plaster_wall", "mossed", (0.56, 0.47, 0.32)), ("sage", "white_plaster_rough_01", "mossed", (0.29, 0.32, 0.22)),
        ("sky", "blue_plaster_weathered", "mossed", (0.29, 0.36, 0.38)), ("white", "painted_plaster_wall", "mossed", (0.6, 0.56, 0.48)),
        ("terracotta", "red_plaster_weathered", "bared", (0.42, 0.17, 0.09)), ("butter", "yellow_plaster", "mossed", (0.58, 0.43, 0.2)))]
    M["stone"] = worn("house_stone", "large_sandstone_blocks_01", M["mossed"], rises + patterned, wanted=(0.44, 0.38, 0.29))
    M["ashlar"] = worn("ashlar", "grey_plaster_02", M["mossed"], 0, wanted=(0.44, 0.4, 0.32))
    M["trim"] = plain("trim_white", base=(0.85, 0.83, 0.78, 1), roughness=0.5)
    M["tiles"] = [worn("tiles_%d" % k, asset, M["moss"], patterned + common.JOINTS, wanted=c) for k, (asset, c) in enumerate((
        ("clay_roof_tiles_03", (0.27, 0.105, 0.055)), ("clay_roof_tiles_03", (0.25, 0.145, 0.09)), ("roof_07", (0.17, 0.115, 0.075))))]
    M["shingles"] = [worn("shingles_%d" % k, asset, M["moss"], patterned + common.JOINTS, wanted=c) for k, (asset, c) in enumerate((
        ("RoofingTiles013A", (0.13, 0.13, 0.125)), ("RoofingTiles013A", (0.17, 0.14, 0.115)), ("clay_roof_tiles_03", (0.2, 0.1, 0.065))))]
    M["glass"] = plain("house_glass", base=(0.08, 0.09, 0.1, 1), roughness=0.05)
    M["shop"] = plain("shop_window", base=(0.08, 0.09, 0.1, 1), roughness=0.05)
    M["paint"] = [plain("paint_%d" % k, base=c + (1,), roughness=0.42) for k, c in enumerate((
        (0.05, 0.13, 0.1), (0.24, 0.05, 0.05), (0.05, 0.08, 0.17), (0.09, 0.09, 0.09), (0.3, 0.2, 0.09),
        (0.12, 0.2, 0.24)))]
    M["shutter"] = [plain("shutter_%d" % k, base=c + (1,), roughness=0.55) for k, c in enumerate((
        (0.1, 0.22, 0.15), (0.12, 0.2, 0.32), (0.35, 0.12, 0.08), (0.3, 0.29, 0.26)))]
    M["cloth"] = [plain("awning_%d" % k, base=c + (1,), roughness=0.9) for k, c in enumerate((
        (0.62, 0.07, 0.06), (0.05, 0.25, 0.14), (0.06, 0.15, 0.36), (0.8, 0.5, 0.1), (0.45, 0.1, 0.2)))]
    M["canvas"] = plain("awning_pale", base=(0.86, 0.82, 0.73, 1), roughness=0.9)
    M["gold"] = plain("sign_gold", base=(0.85, 0.62, 0.25, 1), roughness=0.35, metallic=0.9)
    M["iron"] = plain("wrought_iron", base=(0.03, 0.03, 0.03, 1), roughness=0.5, metallic=0.6)
    M["gutter"] = plain("gutter", base=(0.3, 0.3, 0.29, 1), roughness=0.45, metallic=0.6)
    M["boards"] = [worn("boards_%d" % k, "WoodSiding009", M["bared_wood"], rises + patterned, wanted=tuple(0.62 * v ** 1.6 for v in c)) for k, c in enumerate((
        (0.95, 0.94, 0.9), (0.55, 0.66, 0.72), (0.88, 0.8, 0.58), (0.55, 0.62, 0.52), (0.72, 0.42, 0.36),
        (0.62, 0.6, 0.57)))]
    M["deck"] = sm("deck", "Wood049", base=(0.6, 0.5, 0.42, 1))
    M["brick"] = worn("house_brick", "castle_brick_07", M["mossed"], rises + patterned, wanted=(0.24, 0.115, 0.075))
    M["clock"] = plain("clock_face", base=(0.93, 0.91, 0.84, 1), roughness=0.4)
    M["copper"] = plain("copper_roof", base=(0.2, 0.42, 0.36, 1), roughness=0.55, metallic=0.3)
    M["plants"] = plain("leaves_dark", base=(0.06, 0.16, 0.05, 1), roughness=0.8)
    M["blooms"] = [plain("bloom_%d" % k, base=c + (1,), roughness=0.7) for k, c in enumerate((
        (0.75, 0.05, 0.08), (0.8, 0.25, 0.45), (0.9, 0.6, 0.1), (0.85, 0.82, 0.8), (0.4, 0.15, 0.55)))]
    return M


class Wall:
    """An upright wall from `a` to `b2` (points in x, y), seen from its
    right going along: positions on it are given along it, up it and out
    from it."""

    def __init__(self, b, a, b2):
        self.b = b
        self.a = a
        n = math.dist(a, b2)
        self.long = n
        self.d = ((b2[0] - a[0]) / n, (b2[1] - a[1]) / n)
        self.n = (self.d[1], -self.d[0])

    def at(self, u, out, z):
        return (self.a[0] + self.d[0] * u + self.n[0] * out, self.a[1] + self.d[1] * u + self.n[1] * out, z)

    def panel(self, u0, u1, z0, z1, out, mat, scale=0.5, uv=None):
        if u1 - u0 < 1e-4 or z1 - z0 < 1e-4:
            return
        k = self.b.add([self.at(u0, out, z0), self.at(u1, out, z0), self.at(u1, out, z1), self.at(u0, out, z1)])
        self.b.face([k, k + 1, k + 2, k + 3],
                    uv or [(u0 * scale, z0 * scale), (u1 * scale, z0 * scale), (u1 * scale, z1 * scale), (u0 * scale, z1 * scale)],
                    mat)

    def bar(self, u0, u1, z0, z1, out0, out1, mat, scale=1.0):
        """A block on the wall, from `out0` to `out1` out of it."""
        p = [self.at(u, o, z) for z in (z0, z1) for (u, o) in ((u0, out1), (u1, out1), (u1, out0), (u0, out0))]
        s = self.b.add(p)
        w, h, t = (u1 - u0) * scale, (z1 - z0) * scale, (out1 - out0) * scale
        for f, (x, y) in (((0, 1, 5, 4), (w, h)), ((1, 2, 6, 5), (t, h)), ((2, 3, 7, 6), (w, h)), ((3, 0, 4, 7), (t, h)),
                          ((4, 5, 6, 7), (w, t)), ((3, 2, 1, 0), (w, t))):
            self.b.face([s + i for i in f], [(0, 0), (x, 0), (x, y), (0, y)], mat)

    def wall(self, z0, z1, mat, holes, scale=0.5, deep=0.16, reveal=None):
        """The wall itself from z0 to z1 but for `holes`, each (u0, u1, z0,
        z1), whose sides run `deep` in."""
        us = sorted({0.0, self.long} | {v for h in holes for v in h[:2]})
        zs = sorted({z0, z1} | {v for h in holes for v in h[2:4]})
        for za, zb in zip(zs, zs[1:]):
            # Runs of wall between the holes, each one panel.
            start = None
            for ua, ub in zip(us, us[1:]):
                mu, mz = (ua + ub) / 2, (za + zb) / 2
                hole = any(h[0] < mu < h[1] and h[2] < mz < h[3] for h in holes)
                if hole and start is not None:
                    self.panel(start, ua, za, zb, 0.0, mat, scale)
                    start = None
                elif not hole and start is None:
                    start = ua
            if start is not None:
                self.panel(start, self.long, za, zb, 0.0, mat, scale)
        r = reveal or mat
        for (u0, u1, h0, h1) in holes:
            for (p, q) in (((u0, h0), (u0, h1)), ((u1, h1), (u1, h0)), ((u1, h0), (u0, h0)), ((u0, h1), (u1, h1))):
                k = self.b.add([self.at(p[0], 0.0, p[1]), self.at(q[0], 0.0, q[1]), self.at(q[0], -deep, q[1]),
                                self.at(p[0], -deep, p[1])])
                # Seen from inside the hole.
                self.b.face([k + 3, k + 2, k + 1, k], [(0, 0.2), (1, 0.2), (1, 0), (0, 0)], r)

    def window(self, h, frame, panes=(2, 3), deep=0.16, sill=None, glass=None, head=None, shutters=None, open_by=0.0):
        """A window filling hole `h`: glass at its back, a frame, bars
        between `panes` across and up, and, given materials, a sill, a
        `head` over it and `shutters` folded back either side."""
        u0, u1, z0, z1 = h
        t = 0.055
        self.panel(u0, u1, z0, z1, -deep, glass or M["glass"], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        o0, o1 = -deep, -deep + 0.06
        self.bar(u0, u0 + t, z0, z1, o0, o1, frame)
        self.bar(u1 - t, u1, z0, z1, o0, o1, frame)
        self.bar(u0 + t, u1 - t, z0, z0 + t, o0, o1, frame)
        self.bar(u0 + t, u1 - t, z1 - t, z1, o0, o1, frame)
        for k in range(1, panes[0]):
            u = u0 + (u1 - u0) * k / panes[0]
            wide = 0.035 if panes[0] == 2 else 0.018
            self.bar(u - wide, u + wide, z0 + t, z1 - t, o0, o1, frame)
        for k in range(1, panes[1]):
            z = z0 + (z1 - z0) * k / panes[1]
            self.bar(u0 + t, u1 - t, z - 0.015, z + 0.015, o0, o1 - 0.01, frame)
        if sill is not None:
            self.bar(u0 - 0.1, u1 + 0.1, z0 - 0.09, z0, -deep, 0.1, sill)
        if head is not None:
            self.bar(u0 - 0.12, u1 + 0.12, z1, z1 + 0.14, -0.02, 0.045, head)
        if shutters is not None:
            w = (u1 - u0) / 2
            for a in (u0 - w - 0.03, u1 + 0.03):
                self.bar(a, a + w, z0, z1, 0.0, 0.045, shutters)
                # Slats, seen as shadow lines.
                z = z0 + 0.1
                while z < z1 - 0.1:
                    if abs(z - (z0 + z1) / 2) > 0.08:
                        self.bar(a + 0.06, a + w - 0.06, z, z + 0.028, 0.045, 0.062, shutters)
                    z += 0.075

    def door(self, h, mat, deep=0.2, light=True):
        """A panelled door filling hole `h`, a light over it."""
        u0, u1, z0, z1 = h
        top = z1 - 0.42 if light and z1 - z0 > 2.35 else z1
        self.panel(u0, u1, z0, top, -deep, mat)
        if top < z1:
            self.panel(u0, u1, top, z1, -deep, M["glass"], uv=[(0, 0.6), (1, 0.6), (1, 1), (0, 1)])
            self.bar(u0, u1, top - 0.04, top + 0.04, -deep, -deep + 0.08, M["trim"])
        w = u1 - u0
        for (a, c, lo, hi) in ((0.12, 0.45, 0.08, 0.42), (0.55, 0.88, 0.08, 0.42), (0.12, 0.45, 0.5, 0.93), (0.55, 0.88, 0.5, 0.93)):
            hh = top - z0
            self.bar(u0 + w * a, u0 + w * c, z0 + hh * lo, z0 + hh * hi, -deep, -deep + 0.03, mat)
        self.bar(u1 - 0.14, u1 - 0.08, z0 + 1.0, z0 + 1.06, -deep, -deep + 0.1, M["gold"])
        for (a, c, lo, hi) in ((u0, u0 + 0.06, z0, z1), (u1 - 0.06, u1, z0, z1), (u0, u1, z1 - 0.06, z1)):
            self.bar(a, c, lo, hi, -deep, -deep + 0.07, M["trim"])


def letters(b, wall, text, u, z, high, mat, out=0.03):
    """`text` in raised letters `high` tall on `wall`, centred at `u`."""
    c = bpy.data.curves.new("letters", "FONT")
    c.body = text
    c.size = high * 1.35
    c.align_x = "CENTER"
    c.extrude = 0.012
    c.resolution_u = 2
    o = bpy.data.objects.new("letters", c)
    bpy.context.scene.collection.objects.link(o)
    deps = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(deps).to_mesh()
    base = b.add([wall.at(u + v.co.x, out + v.co.z, z + v.co.y) for v in me.vertices])
    for p in me.polygons:
        idx = [base + i for i in p.vertices]
        b.face(idx, [(0, 0)] * len(idx), mat)
    o.evaluated_get(deps).to_mesh_clear()
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)


def awning(wall, u0, u1, z, reach, colour, stripes=True, drop=0.62):
    """A cloth awning out from `wall` over u0 to u1, its top at z, striped,
    a scalloped edge hanging from its front."""
    b = wall.b
    n = max(2, int(round((u1 - u0) / 0.32)))
    for k in range(n):
        a, c = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        mat = M["canvas"] if stripes and k % 2 else colour
        for flip in (0, 1):
            q = [wall.at(a, reach, z - drop - flip * 0.012), wall.at(c, reach, z - drop - flip * 0.012),
                 wall.at(c, 0.02, z - flip * 0.012), wall.at(a, 0.02, z - flip * 0.012)]
            i = b.add(q if not flip else q[::-1])
            b.face([i, i + 1, i + 2, i + 3], [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
            m = (a + c) / 2
            lip = [wall.at(a, reach, z - drop - 0.14), wall.at(m, reach, z - drop - 0.22), wall.at(c, reach, z - drop - 0.14),
                   wall.at(c, reach, z - drop), wall.at(a, reach, z - drop)]
            i = b.add(lip if not flip else lip[::-1])
            b.face([i + j for j in range(5)], [(0, 0)] * 5, mat)
    for u in (u0 + 0.05, u1 - 0.05):
        beam(b, wall.at(u, 0.02, z - drop - 0.25), wall.at(u, reach - 0.03, z - drop - 0.02), 0.012, M["iron"])


def beam(b, p, q, r, mat, sides=6):
    """A round bar from `p` to `q`, `r` across its half."""
    p, q = Vector(p), Vector(q)
    d = q - p
    if d.length > 1e-5:
        cylinder(b, tuple(p), d.length, r, mat, sides=sides, axis=tuple(d))


def slab(b, pts, mat, thick=0.12, scale=0.5, under=None):
    """A sloping roof plane through four points, eaves first, tiled up it,
    `thick` deep, its underside in `under`."""
    p = [Vector(v) for v in pts]
    n = (p[1] - p[0]).cross(p[3] - p[0]).normalized()
    w, h = (p[1] - p[0]).length * scale, (p[3] - p[0]).length * scale
    k = b.add([tuple(v) for v in p] + [tuple(v - n * thick) for v in p])
    top = (p[2] - p[3]).length * scale
    b.face([k, k + 1, k + 2, k + 3], [(0, 0), (w, 0), ((w + top) / 2, h), ((w - top) / 2, h)], mat)
    b.face([k + 7, k + 6, k + 5, k + 4], [(0, 0), (w, 0), (w, h), (0, h)], under or M["trim"])
    for a, c in ((0, 1), (1, 2), (2, 3), (3, 0)):
        b.face([k + 4 + a, k + 4 + c, k + c, k + a], [(0, 0), (1, 0), (1, 0.1), (0, 0.1)], under or M["trim"])


def triangle(b, pts, mat, scale=0.5):
    k = b.add(pts)
    a = pts[0]
    b.face([k, k + 1, k + 2], [(math.dist(a[:2], p[:2]) * scale, p[2] * scale) for p in pts], mat)


def chimney(b, x, y, z0, z1, mat, pots=2):
    box(b, (x - 0.35, y - 0.28, z0), (x + 0.35, y + 0.28, z1), mat, 0.5)
    box(b, (x - 0.42, y - 0.35, z1 - 0.18), (x + 0.42, y + 0.35, z1), M["ashlar"], 1.0)
    for k in range(pots):
        cylinder(b, (x - 0.17 + 0.34 * k / max(pots - 1, 1), y, z1), 0.42, 0.11, M["tiles"][0], sides=10, top_radius=0.085)


def dormer(b, x, wide, y_at, z, high, slope, wall_mat, roof_mat, frame):
    """A dormer window standing out of a roof rising along +y from the
    front, its front at y_at, its foot at z, `slope` the roof's rise a
    metre."""
    w = Wall(b, (x - wide / 2, y_at), (x + wide / 2, y_at))
    h = (0.16, wide - 0.16, z + 0.12, z + high - 0.1)
    w.wall(z - 0.3, z + high, wall_mat, [h], deep=0.08)
    w.window(h, frame, panes=(2, 2), deep=0.08)
    back = y_at + (high + 0.3) / slope
    for side in (-1, 1):
        xs = x + side * wide / 2
        pts = [(xs, y_at, z - 0.3), (xs, y_at, z + high), (xs, back, z + high)]
        triangle(b, pts if side < 0 else pts[::-1], wall_mat)
    ridge = z + high + wide * 0.42
    deep = y_at + (ridge - z + 0.3) / slope
    front = [(x - wide / 2, y_at, z + high), (x + wide / 2, y_at, z + high), (x, y_at, ridge)]
    triangle(b, front, wall_mat)
    o = 0.14
    drop = 0.42 * 2 * o
    slab(b, [(x + wide / 2 + o, y_at - 0.18, z + high - drop + 0.05), (x + wide / 2 + o, back, z + high - drop + 0.05),
             (x, deep, ridge + 0.05), (x, y_at - 0.18, ridge + 0.05)], roof_mat, 0.08)
    slab(b, [(x - wide / 2 - o, back, z + high - drop + 0.05), (x - wide / 2 - o, y_at - 0.18, z + high - drop + 0.05),
             (x, y_at - 0.18, ridge + 0.05), (x, deep, ridge + 0.05)], roof_mat, 0.08)


def gable_roof(b, x0, x1, y0, y1, z, pitch, mat, wall_mat, along_x=True, over=0.35, ends=0.25):
    """A pitched roof over x0..x1, y0..y1 from eaves at z, its ridge along x
    or along y, rising `pitch` a metre; returns the ridge's height."""
    if along_x:
        half = (y1 - y0) / 2
        ridge = z + half * pitch
        ym = (y0 + y1) / 2
        e = over
        slab(b, [(x0 - ends, y0 - e, z - e * pitch), (x1 + ends, y0 - e, z - e * pitch), (x1 + ends, ym, ridge), (x0 - ends, ym, ridge)],
             mat)
        slab(b, [(x1 + ends, y1 + e, z - e * pitch), (x0 - ends, y1 + e, z - e * pitch), (x0 - ends, ym, ridge), (x1 + ends, ym, ridge)],
             mat)
        triangle(b, [(x0, y1, z), (x0, y0, z), (x0, ym, ridge - 0.12)], wall_mat)
        triangle(b, [(x1, y0, z), (x1, y1, z), (x1, ym, ridge - 0.12)], wall_mat)
        beam(b, (x0 - ends, ym, ridge), (x1 + ends, ym, ridge), 0.09, mat)
        for yy, s in ((y0 - e, -1), (y1 + e, 1)):
            beam(b, (x0 - ends, yy + s * 0.05, z - e * pitch - 0.05), (x1 + ends, yy + s * 0.05, z - e * pitch - 0.05), 0.06, M["gutter"])
    else:
        half = (x1 - x0) / 2
        ridge = z + half * pitch
        xm = (x0 + x1) / 2
        e = over
        slab(b, [(x0 - e, y1 + ends, z - e * pitch), (x0 - e, y0 - ends, z - e * pitch), (xm, y0 - ends, ridge), (xm, y1 + ends, ridge)],
             mat)
        slab(b, [(x1 + e, y0 - ends, z - e * pitch), (x1 + e, y1 + ends, z - e * pitch), (xm, y1 + ends, ridge), (xm, y0 - ends, ridge)],
             mat)
        triangle(b, [(x0, y0, z), (x1, y0, z), (xm, y0, ridge - 0.12)], wall_mat)
        triangle(b, [(x1, y1, z), (x0, y1, z), (xm, y1, ridge - 0.12)], wall_mat)
        beam(b, (xm, y0 - ends, ridge), (xm, y1 + ends, ridge), 0.09, mat)
    return ridge


def flower_box(wall, u0, u1, z, own):
    """A box of flowers on the sill from u0 to u1 at z."""
    wall.bar(u0, u1, z - 0.02, z + 0.17, 0.02, 0.24, M["deck"])
    b = wall.b
    u = u0 + 0.06
    bloom = own.choice(M["blooms"])
    while u < u1 - 0.04:
        r = own.uniform(0.07, 0.12)
        at = wall.at(u, own.uniform(0.08, 0.2), z + 0.17 + r * 0.6)
        ball(b, at, r, M["plants"])
        for _ in range(3):
            ball(b, (at[0] + own.uniform(-r, r), at[1] + own.uniform(-r, r) * 0.8, at[2] + own.uniform(0.2, 1.0) * r), 0.032, bloom)
        u += own.uniform(0.09, 0.14)


def ball(b, at, r, mat):
    """A small round thing, eight-sided."""
    x, y, z = at
    s = b.add([(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)])
    for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
        b.face([s + i for i in f], [(0, 0), (1, 0), (0.5, 1)], mat)


SHOPS = ["BAKERY", "CAFE", "BOOKS", "FLOWERS", "WINES", "CHEESE", "RECORDS", "TAILOR", "ANTIQUES", "PHARMACY", "BICYCLES",
         "GROCER", "BARBER", "TOYS", "HARDWARE", "GALLERY", "TEA ROOM", "BISTRO", "OPTICIAN", "SHOES"]


def shop_name(own):
    """A shop's name, no two alike till they run out."""
    if not SHOPS:
        return "ANTIQUES"
    return SHOPS.pop(own.randrange(len(SHOPS)))


def townhouse(b, own, wide, down=0.6, shop=True, floors=None, gable=None, deep=None):
    """A townhouse `wide` across into `b`: a shop or a door and windows on
    its ground floor, two to four floors over it with shutters and flower
    boxes, a tiled roof with dormers and chimneys. Its walls go `down`
    into the ground. Returns how deep it runs and where its door is."""
    floors = floors or own.choice([2, 3, 3, 3, 4])
    deep = deep or own.uniform(9.0, 11.5)
    wall_mat = own.choice(M["walls"])
    tile = own.choice(M["tiles"])
    paint = own.choice(M["paint"])
    ground, storey = own.uniform(3.4, 3.7), own.uniform(2.85, 3.1)
    top = ground + storey * (floors - 1)
    frame = M["trim"] if own.random() < 0.7 else paint
    front = Wall(b, (0, 0), (wide, 0))
    holes, fills = [], []
    # The ground floor.
    door_at = None
    if shop:
        pad = 0.35
        dw = 1.0
        left = own.random() < 0.5
        door_at = pad + dw / 2 if left else wide - pad - dw / 2
        big = (pad + dw + 0.25, wide - pad, 0.55, ground - 0.75) if left else (pad, wide - pad - dw - 0.25, 0.55, ground - 0.75)
        door = (door_at - dw / 2, door_at + dw / 2, 0.12, ground - 0.75)
        holes += [door, big]
    else:
        n = max(2, int(wide / 2.1))
        cell = wide / n
        at = own.randrange(n)
        for k in range(n):
            c = cell * (k + 0.5)
            if k == at:
                door = (c - 0.5, c + 0.5, 0.3, 2.75)
                holes.append(door)
                door_at = c
            else:
                h = (c - 0.5, c + 0.5, 1.0, 2.65)
                holes.append(h)
                fills.append((h, None))
    # The floors over it, their windows in line.
    n = max(2, int(wide / own.uniform(1.75, 2.2)))
    cell = wide / n
    half = min(0.52, cell * 0.27)
    folded = own.choice(M["shutter"]) if own.random() < 0.72 and cell > half * 4 + 0.05 else None
    boxes = own.random() < 0.55
    for f in range(1, floors):
        z = ground + storey * (f - 1)
        for k in range(n):
            c = cell * (k + 0.5)
            tall = 1.65 if f < floors - 1 or floors == 2 else 1.35
            h = (c - half, c + half, z + 0.75, z + 0.75 + tall)
            holes.append(h)
            fills.append((h, f))
    front.wall(-down, top, wall_mat, holes)
    for h, f in fills:
        front.window(h, frame, panes=(2, 3), sill=M["ashlar"], head=M["ashlar"] if folded is None or f is None else None,
                     shutters=folded if f is not None else None)
        if boxes and f in (1, 2) and own.random() < 0.7:
            flower_box(front, h[0], h[1], h[2], own)
    if shop:
        # Glass from knee height to the fascia, painted timber round it,
        # the shop's name over it and an awning over the pavement.
        u0, u1, z0, z1 = big
        front.window(big, paint, panes=(max(2, int((u1 - u0) / 1.3)), 1), deep=0.12, glass=M["shop"])
        front.bar(u0, u1, 0.0, z0, 0.0, 0.05, paint)
        front.door(door, paint, deep=0.24)
        for u in (0.0, wide - 0.26, (door[1] + big[0]) / 2 - 0.11 if left else (big[1] + door[0]) / 2 - 0.11):
            front.bar(u, u + (0.26 if u in (0.0, wide - 0.26) else 0.22), 0.0, ground - 0.62, 0.0, 0.1, paint)
        front.bar(0.0, wide, ground - 0.66, ground - 0.12, 0.0, 0.13, paint)
        front.bar(-0.03, wide + 0.03, ground - 0.12, ground - 0.02, 0.0, 0.24, M["trim"])
        letters(b, front, shop_name(own), wide / 2, ground - 0.5, 0.24, M["gold"], out=0.145)
        if own.random() < 0.75:
            awning(front, u0 - 0.1, u1 + 0.1, ground - 0.72, own.uniform(1.1, 1.5), own.choice(M["cloth"]), own.random() < 0.7)
    else:
        front.door(door, own.choice(M["paint"]))
        front.bar(door[0] - 0.2, door[1] + 0.2, 0.0, 0.15, 0.0, 0.62, M["ashlar"])
        front.bar(door[0] - 0.12, door[1] + 0.12, 0.15, 0.3, 0.0, 0.34, M["ashlar"])
        front.bar(door[0] - 0.22, door[1] + 0.22, door[3], door[3] + 0.2, 0.0, 0.3, M["ashlar"])
        front.bar(0.0, wide, -0.3, 0.42, 0.0, 0.04, M["ashlar"])
    # A string course over the ground floor and a cornice under the eaves,
    # corner stones on some.
    if own.random() < 0.7:
        front.bar(0.0, wide, ground + storey * 0.0 + 0.12, ground + 0.26, 0.0, 0.06, M["ashlar"])
    front.bar(-0.02, wide + 0.02, top - 0.22, top, 0.0, 0.16, M["ashlar"])
    front.bar(-0.02, wide + 0.02, top - 0.34, top - 0.22, 0.0, 0.08, M["ashlar"])
    if own.random() < 0.45:
        z = ground + 0.3 if shop else 0.45
        k = 0
        while z + 0.3 < top - 0.4:
            w = 0.5 if k % 2 else 0.32
            front.bar(0.0, w, z, z + 0.29, 0.0, 0.035, M["ashlar"])
            front.bar(wide - w, wide, z, z + 0.29, 0.0, 0.035, M["ashlar"])
            z += 0.33
            k += 1
    # Down the front, a rainwater pipe.
    pu = wide - 0.12
    beam(b, front.at(pu, 0.09, 0.1), front.at(pu, 0.09, top - 0.3), 0.045, M["gutter"], sides=8)
    # Sides, a few small windows, and the back.
    for a, c in (((wide, 0), (wide, deep)), ((0, deep), (0, 0))):
        w = Wall(b, a, c)
        hs = []
        for f in range(floors):
            z = (ground + storey * (f - 1) if f else 0.3)
            for u in (deep * 0.36, deep * 0.72):
                if own.random() < 0.6:
                    hs.append((u - 0.38, u + 0.38, z + 0.95, z + 2.15))
        w.wall(-down, top, wall_mat, hs)
        for h in hs:
            w.window(h, frame, panes=(2, 2), sill=M["ashlar"])
    w = Wall(b, (wide, deep), (0, deep))
    hs = []
    for f in range(floors):
        z = (ground + storey * (f - 1) if f else 0.2)
        for k in range(n):
            c = cell * (k + 0.5)
            hs.append((c - 0.45, c + 0.45, z + 0.8, z + 2.2))
    w.wall(-down, top, wall_mat, hs)
    for h in hs:
        w.window(h, frame, panes=(2, 2), sill=M["ashlar"])
    # The roof: its ridge along the street, dormers in its front, or its
    # gable to the street.
    if gable is None:
        gable = wide < 7.5 and own.random() < 0.35
    if gable:
        pitch = own.uniform(0.95, 1.25)
        ridge = gable_roof(b, 0, wide, 0, deep, top, pitch, tile, wall_mat, along_x=False, over=0.12, ends=0.3)
        g = Wall(b, (0, 0), (wide, 0))
        h = (wide / 2 - 0.42, wide / 2 + 0.42, top + 0.5, top + 1.75)
        g.panel(h[0], h[1], h[2], h[3], 0.015, M["glass"], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for (a, c, lo, hi) in ((h[0] - 0.07, h[0], h[2], h[3]), (h[1], h[1] + 0.07, h[2], h[3]), (h[0], h[1], h[2] - 0.08, h[2]),
                               (h[0], h[1], h[3], h[3] + 0.08), (wide / 2 - 0.025, wide / 2 + 0.025, h[2], h[3])):
            g.bar(a, c, lo, hi, 0.0, 0.06, frame)
        chimney(b, wide * 0.72, deep * 0.6, top, ridge + 0.5, M["brick"])
    else:
        pitch = own.uniform(0.75, 1.05)
        ridge = gable_roof(b, 0, wide, 0, deep, top, pitch, tile, wall_mat, along_x=True, over=0.42, ends=0.03)
        if own.random() < 0.75:
            k = max(1, int(wide / 3.2))
            for i in range(k):
                dormer(b, wide * (i + 0.5) / k, 1.25, 0.75, top + 0.75 * pitch, 1.15, pitch, wall_mat, tile, frame)
        for x in ([0.45, wide - 0.45] if own.random() < 0.5 else [wide - 0.45]):
            chimney(b, x, deep * 0.5 + own.uniform(-0.8, 0.8), ridge - 1.6, ridge + own.uniform(0.7, 1.1), M["brick"])
    return deep, (door_at - 0.6, door_at + 0.6)


def town_hall(b, own, down=0.6):
    """The town hall, 21 m across: an arcade along the market under a
    row of tall windows, a clock tower standing over its middle."""
    wide, deep = 21.0, 13.0
    stone, trim = M["stone"], M["ashlar"]
    ground, top = 4.6, 10.4
    front = Wall(b, (0, 0), (wide, 0))
    n = 7
    cell = wide / n
    holes = []
    for k in range(n):
        c = cell * (k + 0.5)
        holes.append((c - 1.05, c + 1.05, 0.0, 3.7))
        holes.append((c - 0.6, c + 0.6, ground + 1.0, ground + 4.3))
    front.wall(-down, top, stone, holes, deep=0.45, reveal=trim)
    for k in range(n):
        c = cell * (k + 0.5)
        lower, upper = holes[2 * k], holes[2 * k + 1]
        front.window(upper, M["trim"], panes=(2, 5), deep=0.3, sill=trim, head=trim)
        # Arches: a ring of stones over each opening of the arcade, the
        # corners filled behind it.
        for i in range(9):
            a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
            pts = [front.at(c + math.cos(a) * r, 0.05, 2.65 + math.sin(a) * r) for a, r in
                   ((a0, 1.05), (a0, 1.38), (a1, 1.38), (a1, 1.05))]
            s = b.add(pts)
            b.face([s, s + 1, s + 2, s + 3], [(0, 0), (0.3, 0), (0.3, 0.3), (0, 0.3)], trim)
            fill = [front.at(c + math.cos(a0) * 1.05, 0.0, 2.65 + math.sin(a0) * 1.05), front.at(c + math.cos(a0) * 1.05, 0.0, 3.7),
                    front.at(c + math.cos(a1) * 1.05, 0.0, 3.7), front.at(c + math.cos(a1) * 1.05, 0.0, 2.65 + math.sin(a1) * 1.05)]
            s = b.add(fill)
            b.face([s, s + 1, s + 2, s + 3], [(0, 0), (0, 0.3), (0.3, 0.3), (0.3, 0)], stone)
            # The arch's own underside, back to the window.
            s = b.add([front.at(c + math.cos(a) * 1.05, out, 2.65 + math.sin(a) * 1.05) for a, out in ((a0, 0.05), (a1, 0.05), (a1, -0.45), (a0, -0.45))])
            b.face([s, s + 1, s + 2, s + 3], [(0, 0), (0.18, 0), (0.18, 0.25), (0, 0.25)], trim)
        if k == n // 2:
            front.door((c - 1.05, c + 1.05, 0.0, 3.7), M["paint"][4], deep=0.45)
        else:
            front.window((c - 1.05, c + 1.05, 0.0, 3.7), M["paint"][3], panes=(3, 3), deep=0.45, glass=M["shop"])
        front.bar(c - cell / 2 - 0.3, c - cell / 2 + 0.3, 0.0, top - 0.5, 0.0, 0.16, trim)
    front.bar(wide - 0.3, wide + 0.05, 0.0, top - 0.5, 0.0, 0.16, trim)
    for z, high, out in ((ground - 0.15, 0.35, 0.26), (top - 0.5, 0.5, 0.45), (0.0, 0.5, 0.2)):
        front.bar(-0.05, wide + 0.05, z, z + high, 0.0, out, trim)
    for a, c in (((wide, 0), (wide, deep)), ((wide, deep), (0, deep)), ((0, deep), (0, 0))):
        w = Wall(b, a, c)
        m = int(w.long / 3)
        hs = [((k + 0.5) * w.long / m - 0.55, (k + 0.5) * w.long / m + 0.55, z, z + 2.4) for k in range(m) for z in (1.2, ground + 1.0)]
        w.wall(-down, top, stone, hs, deep=0.3)
        for h in hs:
            w.window(h, M["trim"], panes=(2, 4), deep=0.3, sill=trim, head=trim)
        w.bar(0.0, w.long, top - 0.5, top, 0.0, 0.45, trim)
    gable_roof(b, 0, wide, 0, deep, top, 0.85, M["tiles"][1], stone, along_x=True, over=0.4, ends=0.1)
    # The tower, its clock on every side, a belfry over it and a copper
    # spire on top.
    c = wide / 2
    half = 2.3
    base, up = top - 1.0, 21.5
    corners = [(c - half, 1.2), (c + half, 1.2), (c + half, 1.2 + 2 * half), (c - half, 1.2 + 2 * half)]
    for i in range(4):
        w = Wall(b, corners[i], corners[(i + 1) % 4])
        hs = [(half - 0.42, half + 0.42, 13.2, 15.6), (half - 1.45, half - 0.2, 18.6, 20.8), (half + 0.2, half + 1.45, 18.6, 20.8)]
        w.wall(base, up, stone, hs, deep=0.35)
        w.window(hs[0], M["trim"], panes=(2, 4), deep=0.3, sill=trim, head=trim)
        for h in hs[1:]:
            z = h[2] + 0.1
            while z < h[3]:
                w.bar(h[0], h[1], z, z + 0.05, -0.3, -0.05, M["paint"][3])
                z += 0.2
            w.panel(h[0], h[1], h[2], h[3], -0.34, M["paint"][3])
        for z, high, out in ((base + 1.2, 0.25, 0.15), (16.0, 0.22, 0.16), (18.0, 0.25, 0.22), (up - 0.35, 0.45, 0.4)):
            w.bar(-out, w.long + out, z, z + high, 0.0, out, trim)
        for u in (0.0, w.long - 0.5):
            w.bar(u, u + 0.5, base, up - 0.35, 0.0, 0.08, trim)
        face, r = 17.1, 0.88
        ring = [w.at(half + math.cos(a) * r, 0.1, face + math.sin(a) * r) for a in [math.tau * k / 32 for k in range(32)]]
        s = b.add(ring)
        b.face([s + k for k in range(32)], [(0, 0)] * 32, M["clock"])
        for k in range(32):
            a0, a1 = math.tau * k / 32, math.tau * (k + 1) / 32
            q = [w.at(half + math.cos(a) * rr, 0.13, face + math.sin(a) * rr) for a, rr in ((a0, r), (a0, r + 0.12), (a1, r + 0.12), (a1, r))]
            s = b.add(q)
            b.face([s, s + 1, s + 2, s + 3], [(0, 0)] * 4, M["gold"])
            # A stone hood round it, out of the wall, and the case's side.
            for rr, o0, o1, mat in ((r + 0.12, 0.13, 0.2, M["gold"]), (r + 0.34, 0.2, 0.0, trim)):
                side = [w.at(half + math.cos(a) * rr, o, face + math.sin(a) * rr) for a, o in ((a0, o0), (a0, o1), (a1, o1), (a1, o0))]
                s = b.add(side)
                b.face([s, s + 1, s + 2, s + 3], [(0, 0), (0, 0.1), (0.1, 0.1), (0.1, 0)], mat)
            s = b.add([w.at(half + math.cos(a) * rr, 0.2, face + math.sin(a) * rr) for a, rr in ((a0, r + 0.12), (a0, r + 0.34), (a1, r + 0.34), (a1, r + 0.12))])
            b.face([s, s + 1, s + 2, s + 3], [(0, 0), (0, 0.11), (0.1, 0.11), (0.1, 0)], trim)
        for k in range(12):
            a = math.tau * k / 12
            beam(b, w.at(half + math.cos(a) * r * 0.78, 0.115, face + math.sin(a) * r * 0.78),
                 w.at(half + math.cos(a) * r * 0.93, 0.115, face + math.sin(a) * r * 0.93), 0.022, M["paint"][3], 4)
        # Just gone ten to six, as the light says.
        for a, long, fat in ((math.radians(90 - 175), 0.42, 0.035), (math.radians(90 - 300), 0.68, 0.025)):
            beam(b, w.at(half, 0.125, face), w.at(half + math.cos(a) * long, 0.125, face + math.sin(a) * long), fat, M["paint"][3], 4)
    mid = (c, 1.2 + half)
    s = b.add([(mid[0] - half - 0.35, mid[1] - half - 0.35, up), (mid[0] + half + 0.35, mid[1] - half - 0.35, up),
               (mid[0] + half + 0.35, mid[1] + half + 0.35, up), (mid[0] - half - 0.35, mid[1] + half + 0.35, up),
               (mid[0] - 0.9, mid[1] - 0.9, up + 2.4), (mid[0] + 0.9, mid[1] - 0.9, up + 2.4), (mid[0] + 0.9, mid[1] + 0.9, up + 2.4),
               (mid[0] - 0.9, mid[1] + 0.9, up + 2.4), (mid[0], mid[1], up + 7.2)])
    for i in range(4):
        j = (i + 1) % 4
        b.face([s + i, s + j, s + 4 + j, s + 4 + i], [(0, 0), (1, 0), (0.8, 1), (0.2, 1)], M["copper"])
        b.face([s + 4 + i, s + 4 + j, s + 8], [(0, 0), (1, 0), (0.5, 2)], M["copper"])
    beam(b, (mid[0], mid[1], up + 7.0), (mid[0], mid[1], up + 8.6), 0.03, M["gold"])
    ball(b, (mid[0], mid[1], up + 7.9), 0.16, M["gold"])
    return wide, deep


def suburb_house(b, own, down=1.6):
    """A timber house of the suburbs, about its middle along x, its front
    at y = 0: boarded walls, a shingled roof, a porch along part of its
    front, on most a cross gable, dormers or a garage. Returns its width
    from its left, its depth, where its path meets it and its garage's
    door, or None."""
    wall_mat = own.choice(M["boards"]) if own.random() < 0.82 else M["brick"]
    roof = own.choice(M["shingles"])
    trim = M["trim"]
    paint = own.choice(M["paint"])
    wide = own.uniform(8.5, 11.5)
    deep = own.uniform(7.5, 9.0)
    lift = 0.55
    storeys = 2 if own.random() < 0.65 else 1
    storey = 2.75
    top = lift + storey * storeys
    pitch = own.uniform(0.6, 0.85)
    folded = own.choice(M["shutter"]) if own.random() < 0.5 else None

    def side(a, c, front=False):
        w = Wall(b, a, c)
        hs, door = [], None
        n = max(2, int(w.long / 2.9))
        cell = w.long / n
        at = own.randrange(n) if front else -1
        for f in range(storeys):
            z = lift + storey * f
            for k in range(n):
                m = cell * (k + 0.5)
                if front and f == 0 and k == at:
                    door = (m - 0.5, m + 0.5, z, z + 2.15)
                elif front or own.random() < 0.75:
                    half = 0.5 if not front or own.random() < 0.6 else 0.8
                    hs.append((m - half, m + half, z + 0.8, z + 2.15))
        w.wall(lift, top, wall_mat, hs + ([door] if door else []), scale=0.4, deep=0.1, reveal=trim)
        w.panel(0, w.long, -down, lift, 0.03, M["ashlar"])
        w.bar(0, w.long, lift - 0.06, lift + 0.08, 0.0, 0.05, trim)
        for h in hs:
            w.window(h, trim, panes=(2, 2) if h[1] - h[0] < 1.2 else (3, 2), deep=0.1, sill=trim, head=trim,
                     shutters=folded if front and h[1] - h[0] < 1.2 else None)
        # Boards up each corner.
        for u in (0.0, w.long - 0.12):
            w.bar(u, u + 0.12, lift, top, 0.0, 0.03, trim)
        if door:
            w.door(door, paint, deep=0.1, light=False)
        return w, door
    front, door = side((0, 0), (wide, 0), True)
    side((wide, 0), (wide, deep))
    side((wide, deep), (0, deep))
    side((0, deep), (0, 0))
    ridge = gable_roof(b, 0, wide, 0, deep, top, pitch, roof, wall_mat, along_x=True, over=0.5, ends=0.4)
    chimney(b, own.choice([0.8, wide - 0.8]), deep * 0.62, top - 0.5, ridge + 0.9, M["brick"], pots=1)
    style = own.random()
    if style < 0.45:
        # A cross gable over part of the front, a window in it.
        gw = wide * own.uniform(0.38, 0.5)
        gx = own.choice([0.4, wide - gw - 0.4])
        gz = top
        peak = gz + gw / 2 * pitch * 1.15
        back = (peak - top) / pitch
        triangle(b, [(gx, -0.02, gz), (gx + gw, -0.02, gz), (gx + gw / 2, -0.02, peak)], wall_mat, 0.4)
        o = 0.35
        drop = o * pitch * 1.15
        slab(b, [(gx + gw + o, -0.5, gz - drop + 0.06), (gx + gw + o, 0.6, gz - drop + 0.06), (gx + gw / 2, back, peak + 0.06),
                 (gx + gw / 2, -0.5, peak + 0.06)], roof)
        slab(b, [(gx - o, 0.6, gz - drop + 0.06), (gx - o, -0.5, gz - drop + 0.06), (gx + gw / 2, -0.5, peak + 0.06),
                 (gx + gw / 2, back, peak + 0.06)], roof)
        g = Wall(b, (gx, -0.02), (gx + gw, -0.02))
        m = gw / 2
        g.panel(m - 0.32, m + 0.32, gz + 0.25, gz + 1.05, 0.012, M["glass"], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for (a, c, lo, hi) in ((m - 0.4, m - 0.32, gz + 0.17, gz + 1.13), (m + 0.32, m + 0.4, gz + 0.17, gz + 1.13),
                               (m - 0.4, m + 0.4, gz + 0.17, gz + 0.25), (m - 0.4, m + 0.4, gz + 1.05, gz + 1.13)):
            g.bar(a, c, lo, hi, 0.0, 0.05, trim)
    elif style < 0.8:
        for x in (wide * 0.27, wide * 0.73):
            dormer(b, x, 1.5, 0.9, top + 0.9 * pitch, 1.1, pitch, wall_mat, roof, trim)
    # The porch: a deck, posts and rails, steps down to the path.
    px0 = 0.2 if own.random() < 0.5 else max(0.2, door[0] - 1.6)
    px1 = wide - 0.2 if own.random() < 0.6 else min(wide - 0.2, door[1] + 1.6)
    out = 2.0
    box(b, (px0, -out, lift - 0.16), (px1, 0.0, lift - 0.02), M["deck"], 0.5)
    box(b, (px0 + 0.05, -out + 0.05, -down), (px1 - 0.05, 0.0, lift - 0.16), M["ashlar"], 0.5)
    eave = lift + 2.5
    posts = max(2, int((px1 - px0) / 2.2) + 1)
    dm = (door[0] + door[1]) / 2
    xs = [px0 + 0.1 + (px1 - px0 - 0.2) * k / (posts - 1) for k in range(posts)]
    for x in xs:
        box(b, (x - 0.07, -out + 0.03, lift), (x + 0.07, -out + 0.17, eave), trim, 1.0)
        box(b, (x - 0.11, -out - 0.01, lift), (x + 0.11, -out + 0.21, lift + 0.18), trim, 1.0)
        box(b, (x - 0.11, -out - 0.01, eave - 0.14), (x + 0.11, -out + 0.21, eave), trim, 1.0)
    box(b, (px0, -out, eave), (px1, -out + 0.2, eave + 0.22), trim, 1.0)

    def rail(p, q):
        n = max(1, int(math.dist(p, q) / 0.14))
        for z in (lift + 0.12, lift + 0.86):
            beam(b, (p[0], p[1], z), (q[0], q[1], z), 0.028, trim, 4)
        for k in range(1, n):
            f = k / n
            x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
            beam(b, (x, y, lift + 0.12), (x, y, lift + 0.86), 0.014, trim, 4)
    for a, c in zip(xs, xs[1:]):
        # Open where the steps come up to the door.
        if c > dm - 0.65 and a < dm + 0.65:
            if dm - 0.65 - a > 0.3:
                rail((a, -out + 0.1), (dm - 0.65, -out + 0.1))
            if c - dm - 0.65 > 0.3:
                rail((dm + 0.65, -out + 0.1), (c, -out + 0.1))
        else:
            rail((a, -out + 0.1), (c, -out + 0.1))
    rail((px0 + 0.1, -out + 0.1), (px0 + 0.1, 0.0))
    rail((px1 - 0.1, -out + 0.1), (px1 - 0.1, 0.0))
    for k in range(4):
        box(b, (dm - 0.6, -out - 0.28 * (4 - k), -down), (dm + 0.6, -out - 0.28 * (3 - k), (lift - 0.02) * (k + 1) / 5), M["ashlar"], 0.5)
    slab(b, [(px0 - 0.25, -out - 0.3, eave + 0.14), (px1 + 0.25, -out - 0.3, eave + 0.14), (px1 + 0.25, 0.0, eave + 0.85),
             (px0 - 0.25, 0.0, eave + 0.85)], roof, 0.1)
    # A garage beside it, a car's width and more.
    garage = None
    if own.random() < 0.72:
        gw, gd = 3.6, 6.2
        gx = wide + 0.02
        gy = own.uniform(0.8, 1.8)
        g0 = 0.12
        gt = g0 + 2.7
        w = Wall(b, (gx, gy), (gx + gw, gy))
        h = (0.45, gw - 0.45, g0, g0 + 2.2)
        w.wall(-down, gt, wall_mat, [h], scale=0.4, deep=0.14, reveal=trim)
        w.panel(h[0], h[1], h[2], h[3], -0.14, trim)
        for k in range(4):
            z = h[2] + 0.55 * k
            w.bar(h[0], h[1], z, z + 0.03, -0.14, -0.115, M["shutter"][3])
            for j in range(4):
                u = h[0] + 0.12 + j * (h[1] - h[0] - 0.12) / 4
                w.bar(u, u + (h[1] - h[0]) / 4 - 0.14, z + 0.1, z + 0.46, -0.14, -0.12, trim)
        for a, c in (((gx + gw, gy), (gx + gw, gy + gd)), ((gx + gw, gy + gd), (gx, gy + gd))):
            Wall(b, a, c).wall(-down, gt, wall_mat, [], scale=0.4)
        gable_roof(b, gx, gx + gw, gy, gy + gd, gt, pitch, roof, wall_mat, along_x=False, over=0.3, ends=0.3)
        garage = (gx + gw / 2, gy)
        wide += gw
    return wide, deep, dm, garage


def stall(b, own):
    """A market stall 2.6 m across, its counter along y = 0 facing -y: a
    timber frame, a striped roof, a table of sloping trays heaped with
    fruit, vegetables, bread or flowers, crates under it."""
    cloth = own.choice(M["cloth"])
    w, d = 2.6, 1.7
    for x in (0.05, w - 0.05):
        for y, h in ((0.05, 2.15), (d - 0.05, 2.65)):
            box(b, (x - 0.035, y - 0.035, 0.0), (x + 0.035, y + 0.035, h), M["deck"], 0.5)
    n = 8
    for k in range(n):
        a, c = -0.15 + (w + 0.3) * k / n, -0.15 + (w + 0.3) * (k + 1) / n
        mat = cloth if k % 2 else M["canvas"]
        for flip in (0, 1):
            t = -0.014 * flip
            for q in ([(a, -0.5, 2.0 + t), (c, -0.5, 2.0 + t), (c, d + 0.1, 2.72 + t), (a, d + 0.1, 2.72 + t)],
                      [(a, -0.5, 1.82), (c, -0.5, 1.82), (c, -0.5, 2.0), (a, -0.5, 2.0)]):
                s = b.add(q if not flip else q[::-1])
                b.face([s, s + 1, s + 2, s + 3], [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
    # The counter: a skirt of cloth, a table, then trays tipped to the
    # shopper.
    box(b, (0.0, 0.1, 0.0), (w, 0.14, 0.72), M["canvas"], 1.0)
    box(b, (0.0, 0.1, 0.72), (w, 1.05, 0.77), M["deck"], 0.5)
    kinds = own.choice([["apple", "orange", "leaf"], ["bread", "bread", "cheese"], ["leaf", "tomato", "aubergine"],
                        ["flower", "flower", "flower"], ["lemon", "apple", "tomato"], ["orange", "leaf", "carrot"]])
    trays = 4
    tw = w / trays
    for row in range(2):
        for k in range(trays):
            x0 = k * tw + 0.03
            y0, z0 = 0.12 + row * 0.46, 0.8 + row * 0.17
            tilt = Matrix.Rotation(0.32, 3, "X")
            centre = Vector((x0 + tw / 2 - 0.03, y0 + 0.22, z0 + 0.05))
            obox(b, tuple(centre), (tw - 0.05, 0.44, 0.02), M["deck"], tilt)
            for sy in (-0.21, 0.21):
                obox(b, tuple(centre + tilt @ Vector((0, sy, 0.05))), (tw - 0.05, 0.02, 0.11), M["deck"], tilt)
            for sx in (-1, 1):
                obox(b, tuple(centre + tilt @ Vector((sx * (tw / 2 - 0.03), 0, 0.05))), (0.02, 0.44, 0.11), M["deck"], tilt)
            goods(b, own, kinds[(k + row) % len(kinds)], centre, tilt, tw - 0.1, 0.4)
    for k in range(3):
        x = own.uniform(0.0, w - 0.5)
        # Under the table, clear of whoever sells behind it.
        box(b, (x, 0.6, 0.0), (x + 0.5, 0.95, 0.3), M["deck"], 0.5)
    return w, d


def goods(b, own, kind, centre, tilt, w, d):
    """A tray's worth of `kind` heaped about `centre`."""
    size = {"apple": 0.042, "orange": 0.045, "tomato": 0.04, "lemon": 0.038, "leaf": 0.085, "bread": 0.08, "cheese": 0.1,
            "aubergine": 0.05, "carrot": 0.03, "flower": 0.05}[kind]
    step = size * 1.75
    for layer in range(1 if size > 0.07 else 2):
        y = -d / 2 + step / 2 + layer * step / 2
        while y < d / 2 - step / 3 - layer * step / 2:
            x = -w / 2 + step / 2 + layer * step / 2
            while x < w / 2 - step / 3 - layer * step / 2:
                at = centre + tilt @ Vector((x + own.uniform(-1, 1) * size * 0.15, y + own.uniform(-1, 1) * size * 0.15,
                                             0.02 + size * (0.9 + layer * 1.3)))
                fruit(b, tuple(at), size, M["goods"][kind] if kind != "flower" else own.choice(M["blooms"]),
                      long=1.9 if kind in ("bread", "carrot", "aubergine") else 1.0)
                if kind == "flower":
                    beam(b, tuple(at), (at.x, at.y, at.z - 0.1), 0.012, M["plants"], 4)
                x += step * (1.0 if kind not in ("bread", "aubergine") else 1.15)
            y += step * (1.0 if kind not in ("bread", "carrot", "aubergine") else 1.9)


def fruit(b, at, r, mat, long=1.0):
    """A round thing `r` across its half, `long` times that along y."""
    rings, sides = 4, 7
    x, y, z = at
    s = b.add([(x, y, z + r)] +
              [(x + math.sin(math.pi * i / rings) * math.cos(math.tau * k / sides) * r,
                y + math.sin(math.pi * i / rings) * math.sin(math.tau * k / sides) * r * long, z + math.cos(math.pi * i / rings) * r)
               for i in range(1, rings) for k in range(sides)] + [(x, y, z - r)])
    last = s + 1 + (rings - 1) * sides
    for k in range(sides):
        j = (k + 1) % sides
        b.face([s, s + 1 + k, s + 1 + j], [(0, 0)] * 3, mat)
        b.face([last, last - sides + j, last - sides + k], [(0, 0)] * 3, mat)
        for i in range(rings - 2):
            a = s + 1 + i * sides
            b.face([a + k, a + sides + k, a + sides + j, a + j], [(0, 0)] * 4, mat)


def goods_materials():
    plain = common.material
    M["goods"] = {n: plain("goods_" + n, base=c + (1,), roughness=r) for n, c, r in (
        ("apple", (0.6, 0.06, 0.05), 0.35), ("orange", (0.9, 0.36, 0.04), 0.5), ("tomato", (0.72, 0.07, 0.03), 0.25),
        ("lemon", (0.9, 0.72, 0.08), 0.45), ("leaf", (0.16, 0.36, 0.08), 0.6), ("bread", (0.62, 0.36, 0.14), 0.8),
        ("cheese", (0.86, 0.68, 0.28), 0.5), ("aubergine", (0.09, 0.03, 0.12), 0.25), ("carrot", (0.85, 0.32, 0.05), 0.55))}
