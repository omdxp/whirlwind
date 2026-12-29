# The town's streets: curves through given points, each with its road,
# kerbs and pavements, meeting wherever they touch. The ground they make
# is one surface, cut along where road, kerb and paving meet by how far
# each point is from every street, so kerbs bend with the road and turn
# smoothly round every corner, on the slope the town stands on. From the
# same curves come the lanes cars keep to and the lines people walk, so
# neither leaves the street. Points are (x, y) in metres.
import bisect
import math

import common
from mathutils import Vector, noise
from terrain import QUAY, river_middle, street_height

# How high kerbs stand over the road, and how wide their stone is.
KERB = 0.13
KERB_WIDTH = 0.26
# How widely two streets' kerbs turn into each other.
TURN = 5.0
CELL = 1.0


class Curve:
    """A smooth curve through `points`, as straight pieces about a metre
    long, measured along."""

    def __init__(self, points):
        self.pts = [points[0]]
        n = len(points)
        for i in range(n - 1):
            p0 = points[i - 1] if i > 0 else (2 * points[0][0] - points[1][0], 2 * points[0][1] - points[1][1])
            p1, p2 = points[i], points[i + 1]
            p3 = points[i + 2] if i + 2 < n else (2 * p2[0] - p1[0], 2 * p2[1] - p1[1])
            # Centripetal, so no loop or cusp however unevenly they lie.
            t0 = 0.0
            t1 = t0 + max(math.dist(p0, p1), 1e-6) ** 0.5
            t2 = t1 + max(math.dist(p1, p2), 1e-6) ** 0.5
            t3 = t2 + max(math.dist(p2, p3), 1e-6) ** 0.5
            steps = max(2, int(math.dist(p1, p2)))
            for k in range(1, steps + 1):
                t = t1 + (t2 - t1) * k / steps

                def mix(a, b, ta, tb):
                    f = (t - ta) / (tb - ta)
                    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                a1, a2, a3 = mix(p0, p1, t0, t1), mix(p1, p2, t1, t2), mix(p2, p3, t2, t3)
                self.pts.append(mix(mix(a1, a2, t0, t2), mix(a2, a3, t1, t3), t1, t2))
        self.along = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.along.append(self.along[-1] + math.dist(a, b))
        self.length = self.along[-1]

    def at(self, s):
        """The point `s` metres along and the way the curve heads there,
        straight on past its ends."""
        if s < 0.0 or s > self.length:
            p, d = self.at(0.0 if s < 0.0 else self.length)
            on = s if s < 0.0 else s - self.length
            return (p[0] + d[0] * on, p[1] + d[1] * on), d
        i = max(0, min(len(self.pts) - 2, bisect.bisect_right(self.along, s) - 1))
        a, b = self.pts[i], self.pts[i + 1]
        span = self.along[i + 1] - self.along[i]
        f = (s - self.along[i]) / span if span > 0 else 0.0
        d = ((b[0] - a[0]) / span, (b[1] - a[1]) / span)
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), d

    def off(self, s, side):
        """The point `side` metres to the left of the curve at `s`."""
        # The way it heads, evened over a few metres so a line beside it
        # bends as smoothly.
        p, _ = self.at(s)
        a, _ = self.at(s - 2.0)
        b, _ = self.at(s + 2.0)
        n = math.dist(a, b)
        d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
        return (p[0] - d[1] * side, p[1] + d[0] * side), d

    def nearest(self, p):
        """How far `p` is from the curve, how far along the nearest point
        is, and which side: positive to the left."""
        best = (1e9, 0.0, 0.0)
        for i in range(len(self.pts) - 1):
            a, b = self.pts[i], self.pts[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
            qx, qy = a[0] + dx * t - p[0], a[1] + dy * t - p[1]
            d2 = qx * qx + qy * qy
            if d2 < best[0]:
                side = dx * (p[1] - a[1]) - dy * (p[0] - a[0])
                best = (d2, self.along[i] + math.sqrt(l2) * t, side)
        d = math.sqrt(best[0])
        return d, best[1], d if best[2] >= 0 else -d


class Street:
    """A street along a curve: `half` its road's width, a pavement `pave`
    wide each side (0 for none), its road and paving in materials `road`
    and `paving`, and whether lines run down it."""

    def __init__(self, name, points, half, pave, road, paving, lined=False, cars=True, ends=(None, None)):
        self.name = name
        self.curve = Curve(points)
        self.half = half
        self.pave = pave
        self.road = road
        self.paving = paving
        self.lined = lined
        self.cars = cars
        # Whether it runs on past an end as another street, no junction.
        self.runs_on = ends
        xs = [p[0] for p in self.curve.pts]
        ys = [p[1] for p in self.curve.pts]
        self.box = (min(xs), max(xs), min(ys), max(ys))

    def apart(self, p, reach):
        """Whether `p` is further than `reach` outside the street's box."""
        return (p[0] < self.box[0] - reach or p[0] > self.box[1] + reach or
                p[1] < self.box[2] - reach or p[1] > self.box[3] + reach)


def quay_line(offset, y0, y1, step=12.0):
    """Points along the river's west side, `offset` metres from its
    middle, from y0 to y1."""
    n = max(1, int(abs(y1 - y0) / step))
    return [(river_middle(y0 + (y1 - y0) * k / n) - offset, y0 + (y1 - y0) * k / n) for k in range(n + 1)]


# How far the riverside road runs from the river's middle: the quay's
# wall, a promenade, then the road.
RIVERSIDE = 28.0
# The bridge meets the riverside road here.
CROSS = (river_middle(0.0) - RIVERSIDE, 0.0)
MARKET = (30.0, 84.0, 6.0, 45.0)


def network():
    """The town's streets: the main one up from the bridge through the old
    town, winding on as the road over the hills; the riverside; lanes
    behind the market square and through the south quarter; and the
    suburbs' roads up the slope."""
    main = [CROSS, (60, 0.8), (38, 2.6), (12, 3.0), (-18, -1.0), (-50, -8.0), (-84, -9.0), (-116, -3.0), (-150, 6.0),
            (-184, 12.0), (-208, 17.0)]
    s = [
        Street("bridge", [(90.0, 0.0), CROSS], 3.4, 2.6, "asphalt", "paving", True, ends=(None, None)),
        Street("main", main, 3.6, 3.4, "asphalt", "paving", True),
        Street("country", [main[-1], (-232, 21), (-290, 14), (-350, 22), (-456, 30)], 3.1, 0.0, "asphalt", "verge", True,
               ends=("main", None)),
        Street("river north", quay_line(RIVERSIDE, 0.0, 62.0) + [(84, 78), (66, 87), (42, 84), (22, 70), (9, 48), (3, 24),
                                                                (2, 2.2)], 3.2, 2.8, "asphalt", "paving", False),
        Street("river south", quay_line(RIVERSIDE, 0.0, -58.0) + [(63, -76), (46, -85), (22, -82), (3, -67), (-10, -44),
                                                                 (-16, -20), (-18, -1.0)], 3.2, 2.8, "asphalt", "paving", False),
        Street("lane", [(38, 2.6), (36, -18), (31, -40), (36, -62), (46, -85)], 2.5, 1.7, "cobbles", "flags", False),
        Street("hill north", [(-50, -8.0), (-54, 18), (-70, 46), (-100, 66), (-138, 72), (-170, 58), (-184, 36),
                              (-184, 12.0)], 2.9, 1.8, "asphalt", "slabs", False),
        Street("hill south", [(-84, -9.0), (-90, -36), (-110, -60), (-144, -72), (-180, -62), (-202, -36), (-212, -8),
                              (-208, 17.0)], 2.9, 1.8, "asphalt", "slabs", False),
        Street("close", [(-116, -3.0), (-117, 14), (-124, 32)], 2.7, 1.8, "asphalt", "slabs", False, cars=False),
    ]
    return s


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def rect_field(p, r, corner=2.0):
    """How far `p` is outside rectangle `r` (x0, x1, y0, y1), its corners
    rounded, below 0 inside."""
    cx, cy = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
    qx = abs(p[0] - cx) - (r[1] - r[0]) / 2 + corner
    qy = abs(p[1] - cy) - (r[3] - r[2]) / 2 + corner
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - corner


class Town:
    """The streets with what's paved between them: the market square and
    the promenade along the quay."""

    def __init__(self, quay_reach):
        self.streets = network()
        self.reach = quay_reach
        self.circle = ((-125.5, 36.0), 7.5)
        self.kept = {}

    def fields(self, p):
        """At `p`: how far off the road, how far off the paving, both below
        0 inside; the street nearest and where along and beside it; and
        what's paved: a street's own, `market` or `promenade`."""
        key = (round(p[0], 4), round(p[1], 4))
        got = self.kept.get(key)
        if got is not None:
            return got
        road = paved = 1e6
        near = (1e6, None, 0.0, 0.0)
        for s in self.streets:
            if s.apart(p, 30.0):
                continue
            d, along, side = s.curve.nearest(p)
            r = d - s.half
            joins = TURN if s.pave > 0 else 2.0
            road = smin(road, r, joins)
            paved = smin(paved, r - s.pave, joins) if s.pave > 0 else min(paved, r)
            if r < near[0]:
                near = (r, s, along, side)
        d = math.dist(p, self.circle[0]) - self.circle[1]
        road = smin(road, d, TURN)
        paved = smin(paved, d - 1.8, TURN)
        what = "street"
        own = near[1].pave if near[1] is not None else 0.0
        m = rect_field(p, MARKET)
        if m < 0 and near[0] > own:
            what = "market"
        paved = min(paved, m)
        out = river_middle(p[1]) - p[0]
        # The promenade, from the quay's wall to the riverside road.
        prom = max(QUAY - out, out - RIVERSIDE, abs(p[1]) - self.reach)
        if prom < 0 and near[0] > 0.0:
            what = "promenade"
        paved = min(paved, prom)
        # Nothing's paved out past the wall.
        over = QUAY - out if abs(p[1]) < self.reach + 6 else -1e6
        paved = max(paved, over)
        road = max(road, over)
        got = (road, paved, near, what)
        self.kept[key] = got
        return got

    def zones(self, p):
        """At `p`, where one kind of ground gives way to another, each below 0
        on it: the promenade, the market, and by its material the road and
        the paving of the streets, by how much nearer they are than any of
        another."""
        key = ("zones", round(p[0], 4), round(p[1], 4))
        got = self.kept.get(key)
        if got is None:
            _, _, near, _ = self.fields(p)
            own = near[1].pave if near[1] is not None else 0.0
            out = river_middle(p[1]) - p[0]
            got = {"promenade": max(QUAY - out, out - RIVERSIDE, abs(p[1]) - self.reach),
                   "market": max(rect_field(p, MARKET), own - near[0]), "road": {}, "paving": {}}
            for s in self.streets:
                r = 60.0 if s.apart(p, 30.0) else s.curve.nearest(p)[0] - s.half
                got["road"][s.road] = min(got["road"].get(s.road, 60.0), r)
                got["paving"][s.paving] = min(got["paving"].get(s.paving, 60.0), r)
            self.kept[key] = got
        return got

    def near(self, x, y):
        """Whether (x, y) is near enough the town's streets to ask after."""
        return -470 < x < 100 and -110 < y < 110

    def paved(self, p):
        """How far `p` is off everything paved, below 0 on it."""
        return self.fields(p)[1]


def split(poly, values):
    """Polygon `poly` split where `values` at its corners cross 0: the part
    below, the part above, and the line between them, which the part
    below lies left of."""
    below, above, line = [], [], []
    n = len(poly)
    for i in range(n):
        p, q, a, b = poly[i], poly[(i + 1) % n], values[i], values[(i + 1) % n]
        (below if a < 0 else above).append(p)
        if (a < 0) != (b < 0):
            t = a / (a - b)
            m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            below.append(m)
            above.append(m)
            # Where it leaves the part below, then where it comes back.
            line.append((m, a < 0))
    if len(line) == 2:
        first = line[0][0] if line[0][1] else line[1][0]
        second = line[1][0] if line[0][1] else line[0][0]
        return below, above, (first, second)
    return below, above, None


def lay(town, b, mats, bounds):
    """The town's ground into builder `b`, in materials `mats` by name: every
    square metre of road, kerb and paving, cut where they meet, kerbs'
    faces standing between."""
    x0, x1, y0, y1 = bounds
    tops = {}

    def top(p, lift):
        key = (round(p[0], 3), round(p[1], 3), round(lift, 3))
        if key not in tops:
            tops[key] = b.add([(p[0], p[1], street_height(p[0], p[1]) + lift)])
        return tops[key]

    def lay_poly(poly, lift, mat, uv):
        # A cut passing right through a corner leaves it there twice, and a
        # face with a corner twice isn't drawn.
        poly = [p for i, p in enumerate(poly) if math.dist(p, poly[i - 1]) > 1e-3]
        if len(poly) < 3:
            return
        area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))
        if abs(area) < 1e-4:
            return
        b.face([top(p, lift) for p in poly], [uv(p) for p in poly], mats[mat])

    def flat(scale):
        return lambda p: (p[0] * scale, p[1] * scale)

    def used(p):
        """How worn what's laid at `p` is, in patches, and how much dirt has
        gathered there: in the gutters, and along the edges of the paving."""
        n = 0.5 * noise.noise(Vector((p[0] / 11.0, p[1] / 11.0, 3.3))) + 0.35 * noise.noise(Vector((p[0] / 3.7, p[1] / 3.7, 8.1)))
        off_road, off_paving, _, _ = town.fields(p)
        edge = -off_road if off_road < 0.0 else max(-off_paving, 0.0)
        return common.ground_uv(max(0.0, min(1.0, 0.36 + 0.8 * n)), 0.95 * math.exp(-edge / 0.45))

    def stand(line, low, high, mat):
        """An upright face along `line`, seen from its left."""
        (ax, ay), (bx, by) = line
        if math.dist(*line) < 1e-4:
            return
        za, zb = street_height(ax, ay), street_height(bx, by)
        k = b.add([(ax, ay, za + low), (bx, by, zb + low), (bx, by, zb + high), (ax, ay, za + high)])
        u = math.dist(*line)
        b.face([k + 3, k + 2, k + 1, k], [(0, high - low), (u, high - low), (u, 0), (0, 0)], mats[mat])
    ny, nx = int((y1 - y0) / CELL), int((x1 - x0) / CELL)
    far = {}
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * CELL, y0 + j * CELL
            block = (i // 8, j // 8)
            if block not in far:
                far[block] = town.paved((x0 + (block[0] * 8 + 4) * CELL, y0 + (block[1] * 8 + 4) * CELL)) > 9.0 * CELL
            if far[block]:
                continue
            centre = (x + CELL / 2, y + CELL / 2)
            f = town.fields(centre)
            if f[1] > 2.0 * CELL:
                continue
            square = [(x, y), (x + CELL, y), (x + CELL, y + CELL), (x, y + CELL)]
            values = [town.fields(p) for p in square]
            _, s, along, side = f[2]
            inside, _, edge = split(square, [v[1] for v in values])
            if len(inside) < 3:
                continue
            if edge is not None:
                # A skirt down from the paving's edge into the ground.
                stand((edge[1], edge[0]), -0.5, KERB if f[0] > 0.5 else 0.02, "kerb" if s is None or s.pave > 0 else s.road)

            def road_at(p):
                return town.fields(p)[0]
            road, rest, kerb = split(inside, [road_at(p) for p in inside])
            # The asphalt runs through where a cobbled lane meets it, a row of
            # stone between the two.
            coat = town.zones(centre)["road"]
            if coat.get("cobbles", 60.0) < 2.0 and coat["asphalt"] < 6.0:
                def off_asphalt(p):
                    return town.zones(p)["road"]["asphalt"] - 0.4
                tar, setts, _ = split(road, [off_asphalt(p) for p in road])
                row, setts, _ = split(setts, [off_asphalt(p) - 0.3 for p in setts]) if len(setts) > 2 else ([], [], None)
                lay_poly(tar, 0.02, "asphalt", used)
                lay_poly(row, 0.02, "kerb", flat(1.0))
                lay_poly(setts, 0.02, "cobbles", used)
            else:
                lay_poly(road, 0.02, s.road if s is not None else "asphalt", used)
            if len(rest) < 3:
                continue
            if kerb is not None:
                stand(kerb, 0.0, KERB, "kerb")
            stone, paving, _ = split(rest, [road_at(p) - KERB_WIDTH for p in rest])
            lay_poly(stone, KERB, "kerb", flat(1.0))
            # Cut along where each kind of paving ends.
            for zone, mat in (("promenade", "flags"), ("market", "setts")):
                if len(paving) > 2:
                    on, paving, _ = split(paving, [town.zones(p)[zone] for p in paving])
                    lay_poly(on, KERB, mat, used)
            if len(paving) < 3 or s is None:
                continue
            # A road with no paving of its own is met by its neighbours'.
            kinds = town.zones(centre)["paving"]
            beside = [k for k in sorted(kinds, key=kinds.get) if k in mats][:2]
            if kinds[beside[1]] < kinds[beside[0]] + 3.0:
                first, second, _ = split(paving, [town.zones(p)["paving"][beside[0]] - town.zones(p)["paving"][beside[1]] for p in paving])
                lay_poly(first, KERB, beside[0], used)
                lay_poly(second, KERB, beside[1], used)
            else:
                lay_poly(paving, KERB, beside[0], used)


def strip(b, curve, s0, s1, side, half, lift, mat, scale=1.0):
    """A band along `curve` from s0 to s1, `half` each way of a line `side`
    metres left of it, laid on the street."""
    n = max(1, int(math.ceil((s1 - s0) / 1.0)))
    last = None
    laid = bool(common.WORN.get(mat.name, (None, 0))[1] & common.LAID)
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        p, _ = curve.off(s, side + half)
        q, _ = curve.off(s, side - half)
        i = b.add([(p[0], p[1], street_height(*p) + lift), (q[0], q[1], street_height(*q) + lift)])
        if last is not None:
            v0, v1 = (s0 + (s1 - s0) * (k - 1) / n) * scale, s * scale
            b.face([last[0] + 1, i + 1, i, last[0]], [common.ground_uv(0.42, 0.12)] * 4 if laid else [(v0, 0), (v1, 0), (v1, 2 * half * scale), (v0, 2 * half * scale)], mat)
        last = (i,)


class Junctions:
    """Where streets meet: each spot with the streets there and where along
    each it lies."""

    def __init__(self, streets):
        self.nodes = []
        for s in streets:
            for end, at in ((0, 0.0), (1, s.curve.length)):
                p = s.curve.at(at)[0]
                self.node(p)
        # Each street, every spot it passes through or ends at.
        self.on = {}
        for s in streets:
            hits = []
            for k, n in enumerate(self.nodes):
                d, along, _ = s.curve.nearest(n)
                if d < 1.5:
                    hits.append((along, k))
            self.on[s.name] = sorted(hits)
        self.arms = [0] * len(self.nodes)
        for s in streets:
            for along, k in self.on[s.name]:
                self.arms[k] += (1 if along > 1.0 else 0) + (1 if along < s.curve.length - 1.0 else 0)

    def node(self, p):
        for k, n in enumerate(self.nodes):
            if math.dist(p, n) < 1.5:
                return k
        self.nodes.append(p)
        return len(self.nodes) - 1

    def meets(self, k):
        return self.arms[k] > 2

    def clear(self, name, s, gap):
        """Whether `s` along street `name` is further than `gap` from every
        spot where streets meet."""
        return all(abs(s - along) > gap or not self.meets(k) for along, k in self.on[name])
