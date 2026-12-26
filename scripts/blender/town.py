# Builds the old town's street `ww valley` opens on, from Poly Haven's CC0
# photoscanned modular facades (urban apartments and a factory), assembled
# piece by piece the way their kits are meant to be: a base along the
# pavement, doors and shop windows on the ground floor, a band over it,
# window bays up each storey, a cornice and crown along the top, piers
# between neighbours, and a body and roof behind each front. The road,
# kerbs and pavements are modelled here in ambientCG's CC0 surfaces, and
# the street is furnished with Poly Haven's scanned lamps, hydrant, bins,
# boxes, air conditioners, fire escapes and a car under its cover.
# Writes town.glb and town.toml, placing the props, into the folder
# given. Run it as `blender -b --python scripts/blender/town.py -- OUTDIR`.
import bpy
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import polyhaven
from common import MeshBuilder, box
from mathutils import Matrix, Vector

CACHE = os.path.join(common.HERE, "..", "..", "fun-out", "polyhaven")
# The road's half width, the pavements' width, and where the fronts stand.
ROAD_HALF = 3.4
PAVEMENT = 3.4
FRONT = ROAD_HALF + PAVEMENT
STREET = (-66.0, 66.0)
# The town round it: streets along x at these offsets across, each built
# up on both sides in blocks along it, a cross street between the blocks.
# The main street's eastern block is built in town.glb; every other side of
# a block is one of the row models, placed.
STREETS = (54.0, 0.0, -54.0)
BLOCKS = ((-66.0, 66.0), (-210.0, -78.0))
CROSS_X = -72.0
TOWN_WEST = -216.0
ROWS = 5
MODULE = 3.0
# How high the fronts stand off the ground on their plinths: two steps up
# from the pavement.
LIFT = 0.45
# How far behind a building's front its yard runs, to where it meets the
# yards of the row behind across the block.
YARD = 20.2
LAMP_SCALE = 1.4
# What roofs are made of, made once materials can be; and where rooftop
# air conditioners go.
ROOF = {"units": []}


def engine(p):
    return (round(p[0], 3), round(p[2], 3), round(-p[1], 3))


def import_kit(name):
    """Imports Poly Haven kit `name` and hides its pieces; returns them by
    name."""
    path = polyhaven.fetch(name, CACHE, "1k")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    pieces = {}
    for o in set(bpy.data.objects) - before:
        # Kits share piece names, which Blender numbers apart.
        pieces[o.name.split(".")[0]] = o
        o.hide_render = True
        o.hide_set(True)
    return pieces


class Kit:
    def __init__(self, name, ground, upper, floors, cornice, crown, plaster_word):
        self.name = name
        self.pieces = import_kit(name)
        self.ground = ground
        self.upper = upper
        self.floors = floors
        self.cornice = cornice
        self.crown = crown
        self.plaster = None
        for o in self.pieces.values():
            for slot in o.material_slots:
                if slot.material and plaster_word in slot.material.name:
                    self.plaster = slot.material

    def has(self, name):
        return name in self.pieces

    def width(self, name):
        o = self.pieces[name]
        return -min(v.co.x for v in o.data.vertices)


class Placer:
    """Linked copies of kit pieces, placed into one collection."""

    def __init__(self):
        self.objects = []

    def put(self, piece, at, turn):
        o = piece.copy()
        o.hide_render = False
        bpy.context.scene.collection.objects.link(o)
        o.hide_set(False)
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")
        o.parent = None
        self.objects.append(o)
        return o


def apartments():
    # Ground-floor bays (each a wall and what fills it), and window bays
    # up the storeys, each with its first, second and third floor's piece.
    return Kit(
        "modular_urban_apartments_facade",
        ground=["door_centered_large_01", "door_centered_small_01", "door_centered_small_02",
                "door_offset_small_01", "door_offset_small_03", "door_window_small_03", "door_window_small_04"],
        upper=[["window_centered_large_01", "window_centered_large_02", "window_centered_large_03"],
               ["window_centered_small_01", "window_centered_small_02", "window_centered_small_03"],
               ["window_centered_double_01", "window_centered_double_02", "window_centered_double_03"],
               ["window_offset_small_01", "window_offset_small_03", "window_offset_small_05"],
               ["door_window_small_01", "door_window_small_05", "door_window_small_09"]],
        floors=(3, 5),
        cornice="cornice_standard_standard_01",
        crown="crown_standard_standard_01",
        plaster_word="plaster",
    )


def factory():
    return Kit(
        "modular_factory_facade",
        ground=["door_recessed_large_01", "door_recessed_small_01", "door_centered_large_01",
                "door_centered_small_01", "door_garage_door_01", "door_garage_centered_01"],
        upper=[["window_centered_large_01", "window_centered_large_02", "window_centered_large_03",
                "window_centered_large_04", "window_centered_large_05", "window_centered_large_06"],
               ["window_centered_medium_01", "window_centered_medium_02", "window_centered_medium_03",
                "window_centered_medium_04", "window_centered_medium_05", "window_centered_medium_06"],
               ["window_centered_double_01", "window_centered_double_02", "window_centered_double_03",
                "window_centered_double_04"],
               ["window_tall_large_01", "window_tall_large_02", "window_tall_large_03", "window_tall_large_04",
                "window_tall_large_05"],
               ["window_offset_small_01", "window_offset_small_03", "window_offset_small_05",
                "window_offset_small_07"]],
        floors=(2, 5),
        cornice="cornice02_standard_standard_01",
        crown="crown_standard_standard_01",
        plaster_word="brick",
    )


def bay(kit, place, name, x, z, y, turn):
    """A wall bay `name` and what fills it, its right edge at x, its foot
    at height z, on the front at y."""
    side = 1 if turn == 0 else -1
    w = kit.width("wall_" + name) if kit.has("wall_" + name) else MODULE
    at = Vector((x, y, z)) if side > 0 else Vector((x - w, y, z))
    if kit.has("wall_" + name):
        place.put(kit.pieces["wall_" + name], at, turn)
    if kit.has(name):
        place.put(kit.pieces[name], at, turn)


def building(kit, place, body, rng, x0, columns, side, front=FRONT):
    """A building `columns` bays wide from x0 along the street, its front
    on `side` (1 north of the road, facing it across -y; -1 south), `front`
    metres from the road's middle."""
    turn = 0.0 if side > 0 else math.pi
    y = side * front
    floors = rng.randint(*kit.floors)
    pattern = [rng.choice(kit.upper) for _ in range(columns)]
    if rng.random() < 0.6:
        # Most fronts repeat one bay across.
        pattern = [pattern[0]] * columns
    # One way in for a narrow front, two for a wide one, never side by
    # side; the ground floor's other bays are windows.
    entrances = {rng.randrange(columns)} if columns < 5 else {1, columns - 2}
    doors = []
    x = x0
    for c in range(columns):
        pieces = pattern[min(c, len(pattern) - 1)]
        if c in entrances:
            g = rng.choice([n for n in kit.ground if "window" not in n] or kit.ground)
            w = kit.width("wall_" + g) if kit.has("wall_" + g) else MODULE
            if w > MODULE + 0.1 and c + int(round(w / MODULE)) > columns:
                g = kit.ground[0]
                w = MODULE
            doors.append((x, x + w))
            DOORS.append((x, x + w, side))
        else:
            g = pieces[0]
            w = MODULE
        bay(kit, place, g, x + w, LIFT, y, turn)
        for f in range(1, floors):
            name = pieces[min(f - 1, len(pieces) - 1)]
            for k in range(int(round(w / MODULE))):
                bay(kit, place, name, x + (k + 1) * MODULE, LIFT + f * MODULE, y, turn)
        x += w
    width = x - x0
    top = floors * MODULE + LIFT
    # Bands along the base, over the ground floor and along the top; no
    # base across a doorway.
    k = 0
    while k * MODULE < width - 0.01:
        right = x0 + (k + 1) * MODULE
        at_x = right if side > 0 else right - MODULE
        in_door = any(a - 0.01 <= right - MODULE / 2 <= b + 0.01 for a, b in doors)
        for name, z in (("base_standard_01", LIFT), ("base_standard_standard_01", LIFT),
                        ("dado_standard_standard_01", LIFT + MODULE - 0.25), (kit.cornice, top),
                        (kit.crown, top + 0.18)):
            if kit.has(name) and not (in_door and name.startswith("base")):
                place.put(kit.pieces[name], Vector((at_x, y, z)), turn)
        k += 1
    piers = {x0: [], x0 + width: []}
    for name in ("wall_pier_standard_01",):
        if kit.has(name):
            for f in range(floors):
                for px in piers:
                    piers[px].append(place.put(kit.pieces[name], Vector((px, y, LIFT + f * MODULE)), turn))
    # The stone plinth the front stands on, and two steps up to each door
    # from the pavement.
    out = -side
    ya, yb = sorted((y, y + out * 0.06))
    box(body, (x0, ya, 0.0), (x0 + width, yb, LIFT), ROOF["coping"], 1.0)
    for a, b in doors:
        for depth, high in ((0.72, LIFT - 0.15), (0.38, LIFT)):
            sa, sb = sorted((y, y + out * depth))
            box(body, (a + 0.12, sa, 0.0), (b - 0.12, sb, high), ROOF["coping"], 1.0)
    # The body behind; a flat tar roof inside parapets on the other three
    # sides, a chimney stack or two, and the odd air conditioner.
    depth = rng.uniform(11.0, 16.0)
    ya, yb = sorted((y + side * 0.5, y + side * depth))
    # Down into the ground, so nothing shows under it.
    box(body, (x0, ya, -0.3), (x0 + width, yb, top - 0.2), kit.plaster, 0.33)
    # The front stands off the body by half a metre. The slot between them
    # is closed down both sides, which show wherever a neighbour is lower
    # or there's none, and over the top by a parapet along the front.
    fa, fb = sorted((y + side * 0.03, y + side * 0.6))
    for xa in (x0, x0 + width - 0.3):
        box(body, (xa, fa, -0.3), (xa + 0.3, fb, top + 0.85), kit.plaster, 0.33)
    box(body, (x0, fa, top - 0.2), (x0 + width, fb, top + 0.85), kit.plaster, 0.33)
    box(body, (x0 - 0.04, fa, top + 0.85), (x0 + width + 0.04, fb + 0.04, top + 0.95), ROOF["coping"], 1.0)
    # Details drawn from a sequence of the building's own, so the town's
    # layout stays as the shared one draws it.
    own = random.Random(int(x0 * 100) * 3 + side * 7 + columns)
    box(body, (x0 + 0.3, ya + 0.3, top - 0.2), (x0 + width - 0.3, yb - 0.3, top), own.choice(ROOF["tars"]), 0.5)
    for (a0, a1, b0, b1) in ((x0, x0 + 0.3, ya, yb), (x0 + width - 0.3, x0 + width, ya, yb),
                             (x0, x0 + width, yb - 0.3, yb) if side > 0 else (x0, x0 + width, ya, ya + 0.3)):
        box(body, (a0, b0, top - 0.2), (a1, b1, top + 0.85), kit.plaster, 0.33)
        box(body, (a0 - 0.04, b0 - 0.04, top + 0.85), (a1 + 0.04, b1 + 0.04, top + 0.95), ROOF["coping"], 1.0)
    for _ in range(rng.randint(1, 2)):
        cx = rng.uniform(x0 + 1.0, x0 + width - 2.0)
        cy = rng.uniform(min(ya, yb) + 2.0, max(ya, yb) - 2.0)
        box(body, (cx, cy, top - 0.2), (cx + 1.0, cy + 0.6, top + rng.uniform(1.6, 2.6)), ROOF["brick"], 1.0)
    ROOF["units"].append(((x0 + width * rng.uniform(0.3, 0.7), (ya + yb) / 2 + side * rng.uniform(-2, 2), top),
                          rng.uniform(0, 360)))
    back(body, own, x0, columns, floors, yb if side > 0 else ya, side)
    yard(body, own, x0, width, yb if side > 0 else ya, y + side * YARD, side)
    # Fire escapes down the back of anything three floors or more, and
    # down the front of some apartment houses, as the law has them.
    if floors >= 3 and columns >= 2:
        c = own.randrange(columns - 1)
        fire_escape(body, own, x0 + (c + 1) * MODULE, yb if side > 0 else ya, side, floors)
        if "apartments" in kit.name and own.random() < 0.35:
            c = own.randrange(columns - 1)
            fire_escape(body, own, x0 + (c + 1) * MODULE, y - side * 0.3, -side, floors)
    roof_details(body, own, x0, width, ya, yb, top)
    BODIES.append((x0, width, y, yb if side > 0 else ya, floors, top, kit, own, piers))
    return width, floors


def window(body, centre, half, z0, z1, normal):
    """A sash window in a wall at `centre` (its across and its depth in
    the wall's plane), facing along `normal`, (1, 0) or (-1, 0) for a
    wall facing x, (0, 1) or (0, -1) for one facing y: glass set back in
    the wall with its texture running 0 to 1 across, as the glass's room
    behind it reads it, a painted frame round it, a bar where the sashes
    meet and two up each, a stone sill under and a lintel over."""
    nx, ny = normal
    # Across the window, along the wall, so that it reads left to right
    # seen from outside.
    ax, ay = -ny, nx
    cx, cy = centre

    def at(u, v, out, z):
        return (cx + ax * u + nx * out, cy + ay * u + ny * out, z)
    s0 = body.add([at(-half, 0, 0.02, z0), at(half, 0, 0.02, z0), at(half, 0, 0.02, z1), at(-half, 0, 0.02, z1)])
    body.face([s0, s0 + 1, s0 + 2, s0 + 3], [(0, 0), (1, 0), (1, 1), (0, 1)], ROOF["glass"])

    def bar(u0, u1, w0, w1, out0, out1, mat):
        pts = [at(u0, 0, out0, w0), at(u1, 0, out1, w1)]
        xs = sorted((pts[0][0], pts[1][0]))
        ys = sorted((pts[0][1], pts[1][1]))
        box(body, (xs[0], ys[0], w0), (xs[1] + (0.001 if xs[0] == xs[1] else 0), ys[1] + (0.001 if ys[0] == ys[1] else 0), w1),
            mat, 1.0)
    frame = ROOF["frame"]
    t = 0.06
    bar(-half - t, -half, z0 - t, z1 + t, 0.0, 0.08, frame)
    bar(half, half + t, z0 - t, z1 + t, 0.0, 0.08, frame)
    bar(-half, half, z0 - t, z0, 0.0, 0.08, frame)
    bar(-half, half, z1, z1 + t, 0.0, 0.08, frame)
    mid = (z0 + z1) / 2
    bar(-half, half, mid - 0.03, mid + 0.03, 0.0, 0.07, frame)
    for u in (-half / 3, half / 3):
        bar(u - 0.015, u + 0.015, z0, z1, 0.0, 0.05, frame)
    bar(-half - 0.12, half + 0.12, z0 - t - 0.08, z0 - t, 0.0, 0.14, ROOF["coping"])
    bar(-half - 0.1, half + 0.1, z1 + t, z1 + t + 0.16, 0.0, 0.07, ROOF["coping"])


def end_walls(place, body):
    """The side walls left open at each end of the row just built, given
    windows on every floor, sills and lintels, and the cornice carried
    round from the front, as a corner building's are; then the row is
    forgotten."""
    if BODIES:
        for (x0, width, y, back_y, floors, top, kit, own, piers), at, out in (
                (BODIES[0], BODIES[0][0], -1), (BODIES[-1], BODIES[-1][0] + BODIES[-1][1], 1)):
            # The kit's pier covers the joint with a neighbour; with none,
            # its edge would stand out past the corner.
            for o in piers[at]:
                place.objects.remove(o)
                bpy.data.objects.remove(o)
            style = own.choice(["quoins", "quoins", "brick", "brick", "rusticated", "plain"])
            # Some brick pilastered corners carry the brick down the whole
            # side, the rest are plaster with the corner standing out.
            brick = own.choice(ROOF["bricks"])
            proud = 0.0
            if style == "brick" and own.random() < 0.5:
                proud = 0.04
                sa, sb = sorted((y + (0.6 if back_y > y else -0.6), back_y))
                xa, xb = sorted((at, at + out * proud))
                box(body, (xa, sa, 0.0), (xb, sb, top - 0.2), brick, 0.5)
            side_wall(body, own, at + out * proud, out, y, back_y, floors, top)
            corner(body, style, brick, at, out, y, 1 if back_y > y else -1, top)
    BODIES.clear()


def corner(body, style, brick, at, out, front, inward, top):
    """The corner where a row's front at y = `front` meets its end wall at
    x = `at` (facing `out` along x, the body `inward` along y from the
    front), dressed in `style`: stone quoins, long and short by turns; a
    pilaster of `brick`; rusticated blocks; or plain plaster. Each wraps the
    corner from a little in front of the front round onto the side, so
    nothing between front and body shows."""
    def xs(a, b):
        return sorted((at + out * a, at + out * b))

    def ys(a, b):
        return sorted((front + inward * a, front + inward * b))
    z = 0.0
    if style == "plain":
        xa, xb = xs(-0.35, 0.05)
        ya, yb = ys(-0.12, 0.9)
        box(body, (xa, ya, 0.0), (xb, yb, top + 0.95), ROOF["corner_plaster"], 0.33)
        return
    if style == "brick":
        xa, xb = xs(-0.5, 0.08)
        ya, yb = ys(-0.16, 1.1)
        box(body, (xa, ya, 0.0), (xb, yb, top + 0.95), brick, 0.5)
        # A stone plinth at its foot and a cap at its head.
        xa, xb = xs(-0.56, 0.14)
        ya, yb = ys(-0.22, 1.16)
        box(body, (xa, ya, 0.0), (xb, yb, LIFT + 0.3), ROOF["coping"], 1.0)
        box(body, (xa, ya, top + 0.85), (xb, yb, top + 1.05), ROOF["coping"], 1.0)
        return
    # Quoins: blocks a third of a metre high, every other one reaching
    # further along each face; rusticated: all alike, with deeper joints.
    xa, xb = xs(-0.3, 0.02)
    ya, yb = ys(-0.1, 0.8)
    box(body, (xa, ya, 0.0), (xb, yb, top + 0.95), ROOF["corner_plaster"], 0.33)
    high = 0.34 if style == "quoins" else 0.42
    joint = 0.03 if style == "quoins" else 0.06
    stone = ROOF["quoin"] if style == "quoins" else ROOF["rustic"]
    k = 0
    while z + high <= top + 0.8:
        long = style == "quoins" and k % 2 == 0
        along_front = 0.75 if long else 0.45
        along_side = 0.45 if long else 0.75
        if style == "rusticated":
            along_front = along_side = 0.6
        # On the front face, out from the corner along x; and down the side,
        # back along y.
        xa, xb = xs(-along_front, 0.07)
        ya, yb = ys(-0.16, -0.08)
        box(body, (xa, ya, z + joint / 2), (xb, yb, z + high - joint / 2), stone, 1.0)
        xa, xb = xs(0.0, 0.07)
        ya, yb = ys(-0.16, along_side)
        box(body, (xa, ya, z + joint / 2), (xb, yb, z + high - joint / 2), stone, 1.0)
        z += high
        k += 1


def side_wall(body, own, face, out, front, back_y, floors, top):
    """Windows down the wall at x = `face` facing `out` along x, from just
    behind the front at y = `front` to just short of the back at `back_y`."""
    lo, hi = sorted((front, back_y))
    n = max(1, int((hi - lo - 1.5) / MODULE))
    span = (hi - lo) / n

    def xs(a, b):
        return min(face + out * a, face + out * b), max(face + out * a, face + out * b)
    for f in range(floors):
        for k in range(n):
            cy = lo + (k + 0.5) * span
            if own.random() < 0.12:
                continue
            z0 = LIFT + f * MODULE + (0.6 if f == 0 else 0.85)
            z1 = z0 + (1.2 if f == 0 else 1.5)
            window(body, (face, cy), 0.45, z0, z1, (out, 0))
    # A plinth at the foot, a band over the ground floor and a cornice
    # under the parapet, as along the front.
    for z, depth, high in ((-0.3, 0.07, 0.3 + LIFT), (LIFT + MODULE - 0.25, 0.06, 0.2), (top - 0.35, 0.18, 0.3)):
        ca, cb = xs(0.0, depth)
        box(body, (ca, lo, z), (cb, hi, z + high), ROOF["coping"], 1.0)


def back(body, own, x0, columns, floors, face, out):
    """The rear wall's windows on the face at y = `face`, `out` the way it
    looks: one a bay on every floor but the odd one bricked up, a stone
    sill under each and a lintel over it, their glass looking into rooms
    as the front's does."""
    for f in range(floors):
        for c in range(columns):
            if own.random() < 0.1:
                continue
            cx = x0 + (c + 0.5) * MODULE
            z0 = LIFT + f * MODULE + (0.5 if f == 0 else 0.85)
            z1 = z0 + (1.3 if f == 0 else 1.55)
            half = 0.5 if own.random() < 0.7 else 0.38
            window(body, (cx, face), half, z0, z1, (0, out))


def yard(body, own, x0, width, face, end, out):
    """The yard behind a building, from its back wall at y = `face` to the
    fence at `end` where it meets the yards of the row behind: a paved
    patio by the back door, timber fences round it, and in many a shed
    and the bins."""
    wood, paving = ROOF["fence"], ROOF["patio"]

    def span(a, b):
        return min(a, b), max(a, b)
    pa, pb = span(face, face + out * 2.6)
    box(body, (x0 + 0.1, pa, 0.0), (x0 + width - 0.1, pb, 0.06), paving, 0.5)
    # Fences: along the back, and down the side it shares with the next
    # yard along, posts every 2.4 m and boards between.
    fa, fb = span(end - out * 0.05, end)
    box(body, (x0, fa, 0.0), (x0 + width, fb, 1.8), wood, 0.5)
    post = x0
    while post <= x0 + width + 0.01:
        ta, tb = span(end - out * 0.12, end + out * 0.04)
        box(body, (post - 0.05, ta, 0.0), (post + 0.05, tb, 1.95), wood, 0.5)
        post += 2.4
    sa, sb = span(face, end)
    box(body, (x0 - 0.025, sa, 0.0), (x0 + 0.025, sb, 1.8), wood, 0.5)
    # A shed at the back of most.
    if own.random() < 0.6 and width > 6:
        sx = own.uniform(x0 + 0.6, x0 + width - 3.0)
        ha, hb = span(end - out * 0.4, end - out * 2.4)
        box(body, (sx, ha, 0.0), (sx + 2.4, hb, 2.0), wood, 0.5)
        common.obox(body, (sx + 1.2, (ha + hb) / 2, 2.15), (2.7, abs(hb - ha) + 0.3, 0.08), ROOF["shed_roof"],
                    Matrix.Rotation(0.12 * out, 3, "X"))
    # The bins by the back wall.
    bx = own.uniform(x0 + 0.5, x0 + width - 2.0)
    for k, colour in enumerate((ROOF["bin_green"], ROOF["bin_grey"])):
        if own.random() < 0.8:
            ba, bb = span(face + out * 0.3, face + out * 0.9)
            box(body, (bx + k * 0.75, ba, 0.06), (bx + k * 0.75 + 0.6, bb, 1.1), colour, 1.0)


def fire_escape(body, own, mid, face, out, floors):
    """A fire escape on the wall at y = `face`, `out` the way it stands
    off it, centred on x = `mid`: a grated landing at every floor above
    the street, iron rails round it, stairs from each down to the next
    turning back on themselves, and a drop ladder hung under the lowest,
    out of reach from the pavement."""
    iron = ROOF["iron"]
    xa, xb = mid - 2.6, mid + 2.6
    deep = 1.15

    def span(a, b):
        return min(a, b), max(a, b)
    for f in range(1, floors):
        z = LIFT + f * MODULE + 0.7
        ya, yb = span(face, face + out * deep)
        # The grating, its rim, and brackets back into the wall.
        box(body, (xa, ya, z - 0.05), (xb, yb, z), iron, 1.0)
        for bx in (xa + 0.2, mid, xb - 0.2):
            ba, bb = span(face, face + out * (deep - 0.1))
            box(body, (bx - 0.03, ba, z - 0.45), (bx + 0.03, bb, z - 0.05), iron, 1.0)
        # Rails along the front and round both ends, a post every metre.
        ra, rb = span(face + out * (deep - 0.04), face + out * deep)
        for h in (0.5, 1.0):
            box(body, (xa, ra, z + h - 0.03), (xb, rb, z + h), iron, 1.0)
            for ex in (xa, xb - 0.04):
                ea, eb = span(face, face + out * deep)
                box(body, (ex, ea, z + h - 0.03), (ex + 0.04, eb, z + h), iron, 1.0)
        px = xa
        while px <= xb:
            box(body, (px, ra, z), (px + 0.04, rb, z + 1.0), iron, 1.0)
            px += 1.0
        if f == 1:
            # The drop ladder, its foot 2.4 m up until it's let down.
            lx = xb - 0.9 if f % 2 else xa + 0.5
            la, lb = span(face + out * (deep - 0.5), face + out * (deep - 0.44))
            for rx in (lx, lx + 0.4):
                box(body, (rx, la, 2.4), (rx + 0.04, lb, z), iron, 1.0)
            rz = 2.55
            while rz < z:
                box(body, (lx, la, rz), (lx + 0.44, lb, rz + 0.03), iron, 1.0)
                rz += 0.3
            continue
        # The stair down to the landing below, along the wall in its outer
        # half, each flight the other way from the one above.
        below = z - MODULE
        run = (xb - xa) - 1.4
        rise = MODULE
        down = 1 if f % 2 == 0 else -1
        x_hi = xa + 0.6 if down > 0 else xb - 0.6
        x_lo = x_hi + down * run
        angle = math.atan2(rise, run)
        cy = face + out * (deep - 0.4)
        length = math.hypot(run, rise)
        tilt = Matrix.Rotation(angle * down, 3, "Y")
        for side_y in (-0.33, 0.33):
            common.obox(body, ((x_hi + x_lo) / 2, cy + side_y, (z + below) / 2), (length, 0.05, 0.16), iron, tilt)
        steps = int(rise / 0.2)
        for k in range(1, steps):
            t = k / steps
            common.obox(body, (x_hi + (x_lo - x_hi) * t, cy, z - rise * t), (0.22, 0.62, 0.03), iron)


def roof_details(body, own, x0, width, ya, yb, top):
    """What stands on a flat roof: a hatch up from the stairs, skylights,
    vent pipes, and on some a timber water tank up on steel legs."""
    lo, hi = min(ya, yb) + 1.2, max(ya, yb) - 1.2

    def spot(w, d):
        return own.uniform(x0 + 0.8, x0 + width - 0.8 - w), own.uniform(lo, hi - d)
    hx, hy = spot(1.0, 1.0)
    box(body, (hx, hy, top), (hx + 1.0, hy + 1.0, top + 0.6), ROOF["coping"], 1.0)
    box(body, (hx + 0.08, hy + 0.08, top + 0.6), (hx + 0.92, hy + 0.92, top + 0.66), ROOF["metal"], 1.0)
    for _ in range(own.randint(0, 3)):
        sx, sy = spot(1.4, 0.9)
        box(body, (sx, sy, top), (sx + 1.4, sy + 0.9, top + 0.25), ROOF["coping"], 1.0)
        box(body, (sx + 0.1, sy + 0.1, top + 0.25), (sx + 1.3, sy + 0.8, top + 0.32), ROOF["skylight"], 1.0)
    for _ in range(own.randint(2, 5)):
        vx, vy = spot(0.2, 0.2)
        common.cylinder(body, (vx, vy, top), own.uniform(0.4, 1.1), own.uniform(0.05, 0.1), ROOF["metal"], sides=8)
    if width > 9 and own.random() < 0.3:
        tx, ty = spot(3.0, 3.0)
        cx, cy = tx + 1.5, ty + 1.5
        legs = own.uniform(2.5, 3.5)
        for lx, ly in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            box(body, (cx + lx * 1.0 - 0.06, cy + ly * 1.0 - 0.06, top), (cx + lx * 1.0 + 0.06, cy + ly * 1.0 + 0.06, top + legs),
                ROOF["metal"], 1.0)
        box(body, (cx - 1.25, cy - 1.25, top + legs), (cx + 1.25, cy + 1.25, top + legs + 0.15), ROOF["metal"], 1.0)
        common.cylinder(body, (cx, cy, top + legs + 0.15), 3.2, 1.2, ROOF["timber"], sides=16)
        common.cylinder(body, (cx, cy, top + legs + 3.35), 0.9, 1.25, ROOF["metal"], sides=16, top_radius=0.1)


def road(b, m, x0, x1, y=0.0, along=True, lined=True, road_end=None):
    """A street from x0 to x1 along x at y, or, not `along`, from x0 to x1
    along y at x = y: its road, kerbs and pavements, the road running on to
    `road_end`'s ends when given."""
    def put(lo, hi, mat, scale=1.0):
        if along:
            box(b, (lo[0], lo[1] + y, lo[2]), (hi[0], hi[1] + y, hi[2]), mat, scale)
        else:
            box(b, (lo[1] + y, lo[0], lo[2]), (hi[1] + y, hi[0], hi[2]), mat, scale)
    r0, r1 = road_end or (x0, x1)
    put((r0, -ROAD_HALF, -0.4), (r1, ROAD_HALF, 0.0), m["asphalt"], 0.25)
    for side in (1, -1):
        # A granite kerb with its edge rounded, then the pavement.
        k0 = side * ROAD_HALF
        ka, kb = sorted((k0, k0 + side * 0.3))
        put((x0, ka, -0.4), (x1, kb, 0.13), m["kerb"], 1.0)
        ca, cb = sorted((k0 + side * 0.02, k0 + side * 0.28))
        put((x0, ca, 0.13), (x1, cb, 0.15), m["kerb"], 1.0)
        pa, pb = sorted((k0 + side * 0.3, side * (FRONT + 0.2)))
        put((x0, pa, -0.4), (x1, pb, 0.15), m["paving"], 0.5)
    # Lines down the road, worn.
    x = r0
    while lined and x < r1 - 3.0:
        put((x, -0.07, 0.0), (x + 3.0, 0.07, 0.004), m["line"])
        x += 7.0


# The streets running along y = x through the town: its three streets
# along x, and three across them at its ends and between its blocks.
# The main street runs on out of town both ways: west to where the
# valley's road takes it, east to the river's bridge, which valley.py
# builds from there.
CROSSES = (TOWN_WEST, CROSS_X, STREET[1] + 6.0)
MAIN_OUT = (TOWN_WEST - 60.0, 87.5)
# How far round a kerb turns at a corner.
KERB_RADIUS = 3.0
KERB_WIDTH = 0.3
KERB_HIGH = 0.15


def streets(b, m):
    """The town's roads, and the pavements round every block, their kerbs
    turning round each corner, with lines down the roads and zebra
    crossings where they meet."""
    west, east = CROSSES[0] - ROAD_HALF, CROSSES[-1] + ROAD_HALF
    north, south = STREETS[0] + ROAD_HALF, STREETS[-1] - ROAD_HALF
    # The roads: each along x whole, the main one on out of town, and
    # those across between them, so none lies over another.
    for y in STREETS:
        x0, x1 = MAIN_OUT if y == 0.0 else (west, east)
        box(b, (x0, y - ROAD_HALF, -0.4), (x1, y + ROAD_HALF, 0.0), m["asphalt"], 0.25)
    for x in CROSSES:
        for y0, y1 in zip(STREETS[1:], STREETS[:-1]):
            box(b, (x - ROAD_HALF, y0 + ROAD_HALF, -0.4), (x + ROAD_HALF, y1 - ROAD_HALF, 0.0), m["asphalt"], 0.25)
    # Each block's pavement, inside the roads round it, out to where its
    # buildings stand: wider along the streets than across the ends.
    for xa, xb in zip(CROSSES[:-1], CROSSES[1:]):
        for ya, yb in zip(STREETS[1:], STREETS[:-1]):
            loop = [(xb - ROAD_HALF, ya + ROAD_HALF), (xb - ROAD_HALF, yb - ROAD_HALF),
                    (xa + ROAD_HALF, yb - ROAD_HALF), (xa + ROAD_HALF, ya + ROAD_HALF)]
            kerb_line(b, m, loop, closed=True, widths=[FRONT - ROAD_HALF - 0.8, PAVEMENT, FRONT - ROAD_HALF - 0.8,
                                                         PAVEMENT])
    # And round the town's outside, north and south of the main street,
    # out along it a way past the town's ends.
    for sign in (1, -1):
        edge = north if sign > 0 else south
        line = [(MAIN_OUT[0] + 20, sign * ROAD_HALF), (west, sign * ROAD_HALF), (west, edge), (east, edge),
                (east, sign * ROAD_HALF), (east + KERB_RADIUS + 4, sign * ROAD_HALF)]
        if sign < 0:
            line.reverse()
        kerb_line(b, m, line, closed=False, widths=[PAVEMENT] * (len(line) - 1))
    # Lines down the middle of every road, stopping short of each corner,
    # and a zebra crossing on each road into a junction.
    clear = ROAD_HALF + KERB_RADIUS + 4.0
    for y in STREETS:
        x0, x1 = MAIN_OUT if y == 0.0 else (west, east)
        dashes(b, m, y, open_road(x0, x1, CROSSES, clear), along=True)
        for x in CROSSES:
            for side in (1, -1):
                at = x + side * (ROAD_HALF + KERB_RADIUS + 1.6)
                if x0 < at < x1:
                    zebra(b, m, at, y, along=True)
    for x in CROSSES:
        for y0, y1 in zip(STREETS[1:], STREETS[:-1]):
            dashes(b, m, x, [y0 + clear, y1 - clear], along=False)
            for at in (y0 + ROAD_HALF + KERB_RADIUS + 1.6, y1 - ROAD_HALF - KERB_RADIUS - 1.6):
                zebra(b, m, x, at, along=False)


def open_road(lo, hi, junctions, clear):
    """The stretches from `lo` to `hi` more than `clear` from every one of
    `junctions`, as a flat list of their ends."""
    stops = [lo]
    for j in sorted(junctions):
        a, c = j - clear, j + clear
        if c <= stops[-1] or a >= hi:
            if c > stops[-1] and a < stops[-1]:
                stops[-1] = c
            continue
        stops += [max(a, stops[-1]), c]
    stops.append(hi)
    ends = []
    for a, c in zip(stops[0::2], stops[1::2]):
        if c - a > 1.0:
            ends += [a, c]
    return ends


def in_junction(x, margin=0.8):
    """Whether x along a street is where a street across meets it, its
    kerbs turning: no place for a lamp or a tree."""
    return any(abs(x - c) < ROAD_HALF + KERB_RADIUS + margin for c in CROSSES)


def dashes(b, m, at, stops, along):
    """Worn dashes down the middle of the road along x at y = `at` (across,
    along y at x = `at`), between each pair of `stops` that's a stretch
    of road rather than a junction."""
    for lo, hi in zip(stops[0::2], stops[1::2]):
        t = lo + 1.0
        while t < hi - 3.0:
            if along:
                box(b, (t, at - 0.07, 0.0), (t + 3.0, at + 0.07, 0.004), m["line"])
            else:
                box(b, (at - 0.07, t, 0.0), (at + 0.07, t + 3.0, 0.004), m["line"])
            t += 7.0


def zebra(b, m, x, y, along):
    """A zebra crossing over the road along x (across, along y) centred
    on (`x`, `y`): stripes half a metre wide the length of the crossing,
    the road's width across."""
    t = -ROAD_HALF + 0.35
    while t < ROAD_HALF - 0.35:
        if along:
            box(b, (x - 1.5, y + t, 0.0), (x + 1.5, y + t + 0.5, 0.005), m["line"])
        else:
            box(b, (x + t, y - 1.5, 0.0), (x + t + 0.5, y + 1.5, 0.005), m["line"])
        t += 1.0


def kerb_line(b, m, points, closed, widths):
    """A pavement along the kerb through `points`, axis-aligned, the
    pavement on the left going along: a granite kerb its edge, turning
    round every corner, then paving out to `widths` (one a stretch) from
    it. Where the pavement's corner points into the road the corner is
    cut round and the road filled in; where the road's does, the pavement
    turns round it."""
    n = len(points)
    stretches = n if closed else n - 1

    def direction(i):
        (ax, ay), (bx, by) = points[i % n], points[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        return (dx / length, dy / length)

    def left(d):
        return (-d[1], d[0])
    # The kerb's road edge as points, each with the way to the pavement
    # from it; a corner's arc in several, an end in one.
    kerb = []
    corners = []
    for i in range(n):
        x, y = points[i]
        if not closed and i in (0, n - 1):
            d = direction(0 if i == 0 else n - 2)
            corners.append([len(kerb)])
            kerb.append(((x, y), left(d), 0))
            continue
        din, dout = direction(i - 1), direction(i)
        turn = din[0] * dout[1] - din[1] * dout[0]
        r = KERB_RADIUS
        start = (x - din[0] * r, y - din[1] * r)
        # A left turn's arc centres on the pavement's side, a right
        # turn's on the road's.
        side = left(din) if turn > 0 else (-left(din)[0], -left(din)[1])
        centre = (start[0] + side[0] * r, start[1] + side[1] * r)
        a0 = math.atan2(start[1] - centre[1], start[0] - centre[0])
        end = (x + dout[0] * r, y + dout[1] * r)
        a1 = math.atan2(end[1] - centre[1], end[0] - centre[0])
        sweep = (a1 - a0 + math.pi) % math.tau - math.pi
        idx = []
        steps = 8
        for k in range(steps + 1):
            a = a0 + sweep * k / steps
            p = (centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r)
            radial = (math.cos(a), math.sin(a))
            towards = (-radial[0], -radial[1]) if turn > 0 else radial
            idx.append(len(kerb))
            kerb.append((p, towards, 0))
        corners.append(idx)
        if turn > 0:
            # The pavement's corner cut round: the road fills it in.
            fan = [b.add([(x, y, 0.0)])] + [b.add([(p[0], p[1], 0.0)]) for p, _, _ in (kerb[j] for j in idx)]
            for k in range(1, len(fan) - 1):
                tri_up(b, [fan[0], fan[k], fan[k + 1]], m["asphalt"], 0.25)
    # Where the paving reaches, behind each corner: the stretches either
    # side's widths out from the corner, square.
    behind = []
    for i in range(n):
        x, y = points[i]
        if not closed and i in (0, n - 1):
            j = 0 if i == 0 else n - 2
            l = left(direction(j))
            behind.append((x + l[0] * widths[j], y + l[1] * widths[j]))
            continue
        li, lo = left(direction(i - 1)), left(direction(i))
        wi, wo = widths[(i - 1) % stretches], widths[i % stretches]
        behind.append((x + li[0] * wi + lo[0] * wo, y + li[1] * wi + lo[1] * wo))
    # The kerb: its face up from the road, its top, then the paving.
    def at(p, towards, out, z):
        return b.add([(p[0] + towards[0] * out, p[1] + towards[1] * out, z)])
    face = [at(p, t, 0.0, -0.05) for p, t, _ in kerb]
    edge = [at(p, t, 0.0, KERB_HIGH) for p, t, _ in kerb]
    inner = [at(p, t, KERB_WIDTH, KERB_HIGH) for p, t, _ in kerb]
    back = [b.add([(q[0], q[1], KERB_HIGH)]) for q in behind]
    order = list(range(len(kerb))) + ([0] if closed else [])
    for a, c in zip(order[:-1], order[1:]):
        quad_up(b, [face[a], face[c], edge[c], edge[a]], m["kerb"], 1.0, vertical=True)
        quad_up(b, [edge[a], edge[c], inner[c], inner[a]], m["kerb"], 1.0)
    for ci, idx in enumerate(corners):
        for a, c in zip(idx[:-1], idx[1:]):
            tri_up(b, [inner[a], inner[c], back[ci]], m["paving"], 0.5)
        if closed or ci < len(corners) - 1:
            nxt = (ci + 1) % len(corners)
            quad_up(b, [inner[idx[-1]], inner[corners[nxt][0]], back[nxt], back[ci]], m["paving"], 0.5)


def _uv(b, i, scale, vertical=False):
    x, y, z = b.verts[i]
    return (x * scale, z * scale) if vertical else (x * scale, y * scale)


def quad_up(b, idx, mat, scale, vertical=False):
    """Quad `idx` of builder `b`'s points facing up, or for an upright one
    facing whichever way it's given, flipped when it faces down."""
    pts = [b.verts[i] for i in idx]
    if not vertical:
        nz = 0.0
        for k in range(4):
            (x0, y0, _), (x1, y1, _) = pts[k], pts[(k + 1) % 4]
            nz += x0 * y1 - x1 * y0
        if nz < 0:
            idx = list(reversed(idx))
    uvs = [_uv(b, i, scale, vertical) for i in idx]
    b.face(idx, uvs, mat)


def tri_up(b, idx, mat, scale):
    """Triangle `idx` of builder `b`'s points, facing up."""
    (x0, y0, _), (x1, y1, _), (x2, y2, _) = [b.verts[i] for i in idx]
    if (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0) < 0:
        idx = list(reversed(idx))
    b.face(idx, [_uv(b, i, scale) for i in idx], mat)


def lamps(rng, layout, x0, x1, y):
    """Lamps and trees in their pits along both sides of the street at y,
    from x0 to x1."""
    for side in (1, -1):
        yaw = 0.0 if side > 0 else 180.0
        x = x0 + 8
        while x < x1 - 4:
            at = (x, y + side * (ROAD_HALF + 0.6), 0.15)
            if not in_junction(x):
                layout["props"].append(("fun-out/polyhaven/street_lamp_01/street_lamp_lit.gltf", engine(at), yaw + 90,
                                        LAMP_SCALE))
                layout["lights"].append((engine((at[0], at[1], 0.15 + 3.27 * LAMP_SCALE)), (1.0, 0.72, 0.42), 16.0))
            tx = x + 9.0
            if tx < x1 - 4 and not in_junction(tx, 1.5):
                ty = y + side * (ROAD_HALF + 1.25)
                layout["props"].append(("assets/models/valley/trees/street_%s.glb" % rng.choice("ab"),
                                        engine((tx, ty, 0.15)), rng.uniform(0, 360), rng.uniform(0.9, 1.1)))
                layout["pits"].append((tx, ty))
            x += 18.0


def row(kits, rng, index, out_dir):
    """Row model `index`: a block's worth of buildings along one side of a
    street, from -66 to 66 along x, their fronts on y = 0 facing -y, their
    bodies behind. Returns where its rooftop air conditioners stand."""
    place = Placer()
    body = MeshBuilder()
    ROOF["units"] = []
    x = STREET[0]
    while STREET[1] - x >= 9.0:
        kit = rng.choice(kits)
        columns = min(rng.randint(3, 6), int((STREET[1] - x) / MODULE))
        w, floors = building(kit, place, body, rng, x, columns, 1, front=0.0)
        x += w
    end_walls(place, body)
    bodies = body.build("row_bodies")
    common.export(os.path.join(out_dir, "row_%d.glb" % index), [("glass", "window")], [bodies] + place.objects)
    for o in place.objects + [bodies]:
        bpy.data.objects.remove(o)
    units = ROOF["units"]
    ROOF["units"] = []
    return units


def clear_of_doors(x, side, half):
    """`x` along the main street, moved clear of the doorways on `side` (and
    their steps) by a prop `half` metres wide each way."""
    for a, b, s in MAIN_DOORS:
        if s == side and a - half - 0.4 < x < b + half + 0.4:
            # Out past whichever end of the doorway is nearer.
            x = a - half - 0.4 if x - a < b - x else b + half + 0.4
    return x


def furnish(rng, layout):
    """The street's props, placed in valley.toml rather than built in."""
    def prop(name, p, yaw, scale=1.0, half=0.5, model=None, centre=0.0):
        # What stands along the fronts keeps out of the doorways; `centre`
        # is how far along x from its origin a model's middle is, unturned.
        x, y, z = p
        side = 1 if y > 0 else -1
        mid = x + centre * math.cos(math.radians(yaw))
        p = (x + clear_of_doors(mid, side, half) - mid, y, z)
        model = model or "fun-out/polyhaven/%s/%s_1k.gltf" % (name, name)
        layout["props"].append((model, engine(p), yaw, scale))
    x0, x1 = STREET
    for side in (1, -1):
        yaw = 0.0 if side > 0 else 180.0
        x = x0 + 8
        while x < x1 - 4:
            # The scanned lamp is a short garden lantern; made a street
            # lamp's height, its bulb burns 4.6 metres up.
            at = (x, side * (ROAD_HALF + 0.6), 0.15)
            layout["props"].append(("fun-out/polyhaven/street_lamp_01/street_lamp_lit.gltf", engine(at), yaw + 90,
                                    LAMP_SCALE))
            layout["lights"].append((engine((at[0], at[1], 0.15 + 3.27 * LAMP_SCALE)), (1.0, 0.72, 0.42), 16.0))
            # A street tree in its pit halfway to the next lamp.
            tx = x + 9.0
            if tx < x1 - 4:
                ty = side * (ROAD_HALF + 1.25)
                layout["props"].append(("assets/models/valley/trees/street_%s.glb" % rng.choice("ab"),
                                        engine((tx, ty, 0.15)), rng.uniform(0, 360), rng.uniform(0.9, 1.1)))
                layout["pits"].append((tx, ty))
            x += 18.0
        layout["props"].append(("fun-out/polyhaven/fire_hydrant/fire_hydrant_aged.gltf",
                                engine((x0 + 31 if side > 0 else x0 + 74, side * (ROAD_HALF + 0.75), 0.15)),
                                rng.uniform(0, 360), 1.0))
        for k in range(4):
            prop("metal_trash_can", (x0 + 20 + k * 31 + side * 5, side * (FRONT - 0.5), 0.15), rng.uniform(0, 360))
        for k in range(3):
            prop("utility_box_01", (x0 + 14 + k * 40 + side * 9, side * (FRONT - 0.35), 0.15), yaw)
        # The seating kit lays out spare pieces beside its bench: only the
        # bench is kept.
        prop("modular_street_seating", (x0 + 52 if side > 0 else x0 + 96, side * (FRONT - 1.0), 0.15), yaw,
             half=1.4, centre=-1.16, model="fun-out/polyhaven/modular_street_seating/modular_street_seating_1k.gltf#" + BENCH)



# Every doorway built, from one end to the other along x and the side it
# faces; and those of the main street, which the street's props keep out of.
DOORS = []
MAIN_DOORS = []
# The buildings of the row being built, end to end: each one's start and
# width along x, its front, its back, floors, roof height, kit and own
# random sequence.
BODIES = []
BENCH = "legs_single,legs_double,crossbar,seat,seat_back,back_support_r,back_support_l,arm_rest_01,arm_rest_02"


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(out_dir, exist_ok=True)
    common.reset()
    rng = random.Random(11)
    kits = [apartments(), factory()]
    # The factory kit's brick is one part of a sheet of its pieces' faces,
    # which tiled across a whole wall shows the rest of the sheet: bodies
    # are built in a brick that tiles.
    kits[1].plaster = common.surface_material("body_brick", "Bricks059", scale=(1.5, 1.5), base=(0.78, 0.52, 0.44, 1))
    ROOF["tar"] = common.surface_material("roof_tar", "Asphalt026C", roughness=0.9, matte=True)
    # Roofs tarred at different times: one weathered grey, one darker and
    # newer, one of pale gravel.
    ROOF["tars"] = [ROOF["tar"],
                    common.surface_material("roof_tar_new", "Asphalt026C", base=(0.65, 0.65, 0.67, 1), roughness=0.85,
                                            matte=True),
                    common.surface_material("roof_gravel", "Gravel023", base=(0.34, 0.33, 0.31, 1), roughness=1.0,
                                            matte=True)]
    ROOF["glass"] = common.material("rear_glass", base=(0.08, 0.09, 0.1, 1), roughness=0.05)
    ROOF["skylight"] = common.material("skylight", base=(0.12, 0.14, 0.16, 1), roughness=0.08, metallic=0.3)
    ROOF["metal"] = common.material("roof_metal", base=(0.42, 0.42, 0.4, 1), roughness=0.5, metallic=0.8)
    ROOF["fence"] = common.surface_material("fence_wood", "Wood049", base=(0.72, 0.62, 0.52, 1))
    ROOF["patio"] = common.surface_material("patio", "PavingStones138", base=(0.85, 0.82, 0.78, 1))
    ROOF["shed_roof"] = common.material("shed_roof", base=(0.12, 0.13, 0.12, 1), roughness=0.7)
    ROOF["bin_green"] = common.material("bin_green", base=(0.05, 0.16, 0.08, 1), roughness=0.5)
    ROOF["bin_grey"] = common.material("bin_grey", base=(0.18, 0.18, 0.19, 1), roughness=0.5)
    ROOF["quoin"] = common.surface_material("quoin_stone", "Concrete034", base=(0.86, 0.83, 0.76, 1))
    ROOF["rustic"] = common.surface_material("rustic_stone", "Concrete034", base=(0.55, 0.5, 0.44, 1))
    # Red, brown and buff.
    ROOF["bricks"] = [common.surface_material("brick_red", "Bricks059", base=(0.78, 0.5, 0.42, 1)),
                      common.surface_material("brick_brown", "Bricks094", base=(0.72, 0.6, 0.55, 1)),
                      common.surface_material("brick_buff", "Bricks097", base=(1.0, 0.92, 0.8, 1))]
    ROOF["corner_plaster"] = common.surface_material("corner_plaster", "Plaster001", base=(0.78, 0.6, 0.5, 1))
    ROOF["frame"] = common.material("window_frame", base=(0.82, 0.8, 0.75, 1), roughness=0.45)
    ROOF["iron"] = common.material("fire_escape_iron", base=(0.05, 0.05, 0.05, 1), roughness=0.55, metallic=0.7)
    ROOF["timber"] = common.surface_material("tank_timber", "WoodSiding008", base=(0.75, 0.68, 0.6, 1))
    ROOF["coping"] = common.surface_material("roof_coping", "Concrete034")
    ROOF["brick"] = common.surface_material("chimney_brick", "Bricks094")
    m = {
        "asphalt": common.surface_material("asphalt", "Asphalt026C", roughness=1.0),
        "kerb": common.surface_material("kerb", "Concrete034"),
        "paving": common.surface_material("paving", "PavingStones138"),
        "line": common.material("road_line", base=(0.78, 0.76, 0.7, 1), roughness=0.7),
    }
    place = Placer()
    body = MeshBuilder()
    for side in (1, -1):
        x = STREET[0]
        while x < STREET[1] - 6:
            kit = rng.choice(kits)
            columns = rng.randint(3, 6)
            w, floors = building(kit, place, body, rng, x, columns, side)
            x += w
        end_walls(place, body)
    MAIN_DOORS.extend(DOORS)
    main_units = ROOF["units"]
    ROOF["units"] = []
    units = [row(kits, random.Random(31 + k), k, out_dir) for k in range(ROWS)]
    ROOF["units"] = main_units
    b = MeshBuilder()
    # The main street runs on past the town both ways, the others end with
    # it; the cross street runs between their pavements.
    streets(b, m)
    ground = b.build("street")
    bodies = body.build("bodies")
    # The kits' unplaced pieces go before export.
    for kit in kits:
        for o in kit.pieces.values():
            bpy.data.objects.remove(o)
    layout = {"props": [], "walkers": [], "lights": [], "pits": []}
    furnish(rng, layout)
    lamps(rng, layout, TOWN_WEST, STREET[0] - 12, 0.0)
    for y in STREETS:
        if y != 0.0:
            lamps(rng, layout, TOWN_WEST, STREET[1], y)
    # Every side of every block but the main street's eastern one, a row.
    k = 0
    for y in STREETS:
        for (a, b2) in BLOCKS:
            for side in (1, -1):
                if y == 0.0 and a == STREET[0]:
                    continue
                cx = (a + b2) / 2
                cy = y + side * FRONT
                turn = 0.0 if side > 0 else math.pi
                which = k % ROWS
                layout["props"].append(("assets/models/valley/row_%d.glb" % which, engine((cx, cy, 0.0)),
                                        math.degrees(turn), 1.0))
                for (ux, uy, uz), yaw in units[which]:
                    c, s = math.cos(turn), math.sin(turn)
                    ROOF["units"].append(((cx + c * ux - s * uy, cy + s * ux + c * uy, uz), yaw + math.degrees(turn)))
                k += 1
    for at, yaw in ROOF["units"]:
        layout["props"].append(("fun-out/polyhaven/exterior_aircon_unit/exterior_aircon_unit_1k.gltf", engine(at),
                                yaw, 1.0))
    pits = MeshBuilder()
    iron = common.material("iron_grate", base=(0.05, 0.05, 0.05, 1), metallic=0.9, roughness=0.55)
    soil = common.surface_material("soil", "Ground078")
    for (tx, ty) in layout["pits"]:
        # A square of soil sunk in the pavement, an iron grate over it.
        box(pits, (tx - 0.75, ty - 0.75, 0.0), (tx + 0.75, ty + 0.75, 0.1), soil, 1.0)
        for k in range(9):
            o = -0.7 + k * 0.175
            box(pits, (tx - 0.75, ty + o - 0.02, 0.13), (tx + 0.75, ty + o + 0.02, 0.155), iron)
            box(pits, (tx + o - 0.02, ty - 0.75, 0.13), (tx + o + 0.02, ty + 0.75, 0.155), iron)
    grates = pits.build("pits")
    common.export(os.path.join(out_dir, "town.glb"), [("glass", "window")], [ground, bodies, grates] + place.objects)
    lines = []
    for model, at, yaw, scale in layout["props"]:
        lines += ["[[prop]]", 'model = "%s"' % model, "at = [%s, %s, %s]" % at,
                  "turn = [0.0, %s, 0.0]" % round(yaw, 2), "scale = %s" % scale, "solid = false", ""]
    for at, colour, reach in layout["lights"]:
        lines += ["[[light]]", "at = [%s, %s, %s]" % at, "color = [%s, %s, %s]" % colour,
                  "range = %s" % reach, ""]
    open(os.path.join(out_dir, "town.toml"), "w", newline="\n").write("\n".join(lines))
    print("TOWN", len(place.objects), "pieces", len(layout["props"]), "props")


main()
