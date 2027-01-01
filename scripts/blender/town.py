# Builds the riverside town `ww valley` is set in, on the streets
# scripts/blender/streets.py lays: a stone quay with a promenade along the
# river, a cobbled market square with its stalls, cafes and town hall,
# old townhouses over their shops, brick blocks up the main street from
# Poly Haven's CC0 photoscanned facades with iron fire escapes down them,
# lanes, and the suburbs' houses in their gardens up the slope. Surfaces
# are ambientCG's CC0 ones, and the streets are furnished with Poly
# Haven's scanned lamps, benches, planters, crates and barrels. Writes
# town.glb, quay.glb and town.toml, which places the props and says where cars
# drive and people walk and stand, into the folder given. Run it as
# `blender -b --python scripts/blender/town.py -- OUTDIR`, or with `quay`
# after the folder for the quay alone. Then scripts/blender/settle.py seats
# all it places on what was built.
import bpy
import math
import os
import random
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import clearing
import houses
import boat
import polyhaven
import streets
from common import MeshBuilder, box, cylinder
from mathutils import Matrix, Vector, noise
from streets import KERB, MARKET, RIVERSIDE, Curve
from terrain import BRIDGE, QUAY, QUAY_REACH, WATER, land_height, river_middle, street_height

CACHE = os.path.join(common.HERE, "..", "..", "fun-out", "polyhaven")
MODULE = 3.0
# Where a facade kit's front stands in its own frame.
FRONT = 0.0
# How high the fronts stand off the ground on their plinths: two steps up
# from the pavement; and how far down into the ground a building goes, for
# the slope it stands on.
LIFT = 0.45
DOWN = 2.6
LAMP_SCALE = 1.4
# What roofs are made of, made once materials can be; and where rooftop
# air conditioners go.
ROOF = {"units": []}
# The building being put up: its start and width along x, its front, its
# back, floors, roof height, kit and own random sequence.
BODIES = []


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
        # Where the building being put up stands.
        self.frame = Matrix.Identity(4)

    def put(self, piece, at, turn, scale=(1.0, 1.0, 1.0)):
        o = piece.copy()
        o.hide_render = False
        bpy.context.scene.collection.objects.link(o)
        o.hide_set(False)
        o.matrix_world = self.frame @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*scale, 1.0))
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
    box(body, (x0, ya, -DOWN), (x0 + width, yb, LIFT), ROOF["coping"], 1.0)
    for a, b in doors:
        for depth, high in ((0.72, LIFT - 0.15), (0.38, LIFT)):
            sa, sb = sorted((y, y + out * depth))
            box(body, (a + 0.12, sa, -DOWN), (b - 0.12, sb, high), ROOF["coping"], 1.0)
    # The body behind; a flat tar roof inside parapets on the other three
    # sides, a chimney stack or two, and the odd air conditioner.
    depth = rng.uniform(11.0, 16.0)
    ya, yb = sorted((y + side * 0.5, y + side * depth))
    # Down into the ground, so nothing shows under it.
    box(body, (x0, ya, -DOWN), (x0 + width, yb, top - 0.2), kit.plaster, 0.33)
    # The front stands off the body by half a metre. The slot between them
    # is closed down both sides, which show wherever a neighbour is lower
    # or there's none, and over the top by a parapet along the front.
    fa, fb = sorted((y + side * 0.03, y + side * 0.6))
    for xa in (x0, x0 + width - 0.3):
        box(body, (xa, fa, -DOWN), (xa + 0.3, fb, top + 0.85), kit.plaster, 0.33)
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
    # An iron fire escape down the front of many of three floors or more,
    # as the law has them.
    if floors >= 3 and columns >= 3 and own.random() < 0.6:
        c = own.randrange(columns - 1)
        fire_escape(place, x0 + (c + 1) * MODULE, y - side * 0.12, floors)
    roof_details(body, own, x0, width, ya, yb, top)
    BODIES.append((x0, width, y, yb if side > 0 else ya, floors, top, kit, own, piers))
    return width, depth, doors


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
                box(body, (xa, sa, -DOWN), (xb, sb, top - 0.2), brick, 0.5)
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
        box(body, (xa, ya, -DOWN), (xb, yb, top + 0.95), ROOF["corner_plaster"], 0.33)
        return
    if style == "brick":
        xa, xb = xs(-0.5, 0.08)
        ya, yb = ys(-0.16, 1.1)
        box(body, (xa, ya, -DOWN), (xb, yb, top + 0.95), brick, 0.5)
        # A stone plinth at its foot and a cap at its head.
        xa, xb = xs(-0.56, 0.14)
        ya, yb = ys(-0.22, 1.16)
        box(body, (xa, ya, -DOWN), (xb, yb, LIFT + 0.3), ROOF["coping"], 1.0)
        box(body, (xa, ya, top + 0.85), (xb, yb, top + 1.05), ROOF["coping"], 1.0)
        return
    # Quoins: blocks a third of a metre high, every other one reaching
    # further along each face; rusticated: all alike, with deeper joints.
    xa, xb = xs(-0.3, 0.02)
    ya, yb = ys(-0.1, 0.8)
    box(body, (xa, ya, -DOWN), (xb, yb, top + 0.95), ROOF["corner_plaster"], 0.33)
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
    for z, depth, high in ((-DOWN, 0.07, DOWN + LIFT), (LIFT + MODULE - 0.25, 0.06, 0.2), (top - 0.35, 0.18, 0.3)):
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


def fire_escape(place, mid, y, floors):
    """An iron fire escape down the front at `y`, centred on x = `mid`: a
    grated landing at every floor above the street with rails round it,
    stairs from each down to the next, and a sliding ladder hung from the
    lowest, its foot out of reach from the pavement."""
    kit = ROOF["escape"]
    turn = 0.0
    # The kit's storey is four metres; its stair is squeezed to three.
    squeeze = MODULE / 4.0

    def put(name, at, scale=(1.0, 1.0, 1.0)):
        piece = kit["modular_fire_escape_" + name]
        o = Vector(piece.matrix_world.translation)
        place.put(piece, Vector((mid, y - 0.78, 0.0)) + Vector(at) + Vector((o.x, o.y, 0.0)), turn, scale)
    for f in range(1, floors):
        z = LIFT + f * MODULE + 0.72
        # The landings' tops lie 0.07 over their pieces' origins, the
        # rails' feet 0.69 under theirs.
        put("platform_bottom" if f == 1 else "platform_middle", (0.0, 0.0, z - 0.07))
        put("railing_bottom" if f == 1 else "railing_middle", (0.0, 0.0, z + (0.69 if f == 1 else 0.64)))
        if f > 1:
            put("platform_railing", (0.0, 0.0, z + 0.91))
            put("stairs", (0.0, 0.0, z - MODULE + 2.41 * squeeze), (1.0, 1.0, squeeze))
    # The ladder, up beside the gap its rail leaves.
    lad = kit["modular_fire_escape_ladder_bottom"]
    z = LIFT + MODULE + 0.72
    place.put(lad, Vector((mid + 1.86, y - 0.78 - 0.61, z + 1.0 - 2.9 * 0.62)), turn, (1.0, 1.0, 0.62))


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


class Ground:
    """What stands where: the footprints of everything built so far, each a
    rectangle turned to its street, so nothing is built over another or
    over a street."""

    def __init__(self, town):
        self.town = town
        self.taken = []

    def spots(self, frame, x0, x1, y0, y1, step=1.5):
        nx, ny = max(1, int(math.ceil((x1 - x0) / step))), max(1, int(math.ceil((y1 - y0) / step)))
        for i in range(nx + 1):
            for j in range(ny + 1):
                p = frame @ Vector((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0.0))
                yield (p.x, p.y)

    def free(self, frame, x0, x1, y0, y1, clear=0.05, off=0.0):
        """Whether the rectangle x0..x1, y0..y1 of `frame` is clear of
        streets, `off` metres from them, and of all that's built."""
        for p in self.spots(frame, x0, x1, y0, y1):
            if self.town.paved(p) < off or p[0] > river_middle(p[1]) - QUAY - 4:
                return False
            if self.inside(p, clear):
                return False
        # And none of what's built has a corner within it.
        back = frame.inverted()
        for (f, a0, a1, b0, b1) in self.taken:
            for q in ((a0, b0), (a1, b0), (a1, b1), (a0, b1), ((a0 + a1) / 2, (b0 + b1) / 2)):
                p = back @ (f @ Vector((q[0], q[1], 0.0)))
                if x0 - clear < p.x < x1 + clear and y0 - clear < p.y < y1 + clear:
                    return False
        return True

    def inside(self, p, clear=0.0):
        """Whether `p` is within `clear` of anything built."""
        for (f, a0, a1, b0, b1) in self.taken:
            t = f.translation
            if abs(p[0] - t.x) + abs(p[1] - t.y) > 70:
                continue
            q = f.inverted() @ Vector((p[0], p[1], 0.0))
            if a0 - clear < q.x < a1 + clear and b0 - clear < q.y < b1 + clear:
                return True
        return False

    def take(self, frame, x0, x1, y0, y1):
        self.taken.append((frame.copy(), x0, x1, y0, y1))


def stands(p, along, z):
    """The frame of a building whose front's left end is at `p`, its front
    running along `along` at height z, its body behind."""
    return Matrix(((along[0], -along[1], 0, p[0]), (along[1], along[0], 0, p[1]), (0, 0, 1, z), (0, 0, 0, 1)))


def level(frame, wide, deep):
    """The height a building `wide` by `deep` in `frame` stands at, that of
    the highest pavement along its front."""
    hs = []
    for k in range(5):
        p = frame @ Vector((wide * k / 4, -0.3, 0.0))
        hs.append(street_height(p.x, p.y))
    return max(hs) + KERB


def chord(line, s, wide, offset, left):
    """Where a front `wide` across stands on street curve `line` from `s`
    along, `offset` from its middle: its left end seen from the street,
    the way it runs, and where along the street it ends."""
    a, _ = line.off(s, offset)
    e = s + wide
    for _ in range(12):
        q, _ = line.off(e, offset)
        e += (wide - math.dist(a, q)) * 0.9
    q, _ = line.off(e, offset)
    n = math.dist(a, q)
    d = ((q[0] - a[0]) / n, (q[1] - a[1]) / n)
    if left:
        return a, d, e
    return q, (-d[0], -d[1]), e


class Builder:
    """Everything the town is built into as it goes up."""

    def __init__(self, town):
        self.town = town
        self.ground = Ground(town)
        self.bodies = MeshBuilder()
        self.houses = MeshBuilder()
        self.things = MeshBuilder()
        self.place = Placer()
        self.props = []
        self.lights = []
        # Doorways, as points props keep clear of.
        self.doors = []

    def company(self):
        """A new company of people, those standing or sitting together."""
        self.companies += 1
        return self.companies - 1

    def stand(self, p, d, does="wait", company=-1):
        """Someone at `p` facing `d`, doing `does` by themselves or with
        the others of `company`."""
        self.standing.append((p, d, does, company))

    def seats(self, p, yaw, places, rng, chance=1.0):
        """People sitting at a bench or table standing at `p` turned `yaw`
        degrees: `places` are its seats, each across and ahead of where it
        stands and which way it faces, in degrees off ahead, together when
        there are two."""
        if rng.random() > chance:
            return
        taken = places if len(places) == 1 or rng.random() < 0.7 else [rng.choice(places)]
        a = math.radians(yaw)
        group = self.company()
        for (x, ahead, off) in taken:
            at = (p[0] + x * math.cos(a) + ahead * math.sin(a), p[1] + x * math.sin(a) - ahead * math.cos(a))
            f = a + math.radians(off)
            self.stand(at, (math.sin(f), -math.cos(f)), "sit", group)

    def prop(self, model, p, yaw, scale=1.0, lift=None):
        """Stands `model` at (x, y), turned `yaw` degrees, on the street or
        `lift` over it."""
        x, y = p[0], p[1]
        z = street_height(x, y) + (KERB if lift is None else lift)
        if len(p) > 2:
            z = p[2]
        if "/" not in model:
            model = "fun-out/polyhaven/%s/%s_1k.gltf" % (model, model)
            polyhaven.fetch(os.path.basename(os.path.dirname(model)), CACHE)
        self.props.append((model, engine((x, y, z)), yaw, scale))

    def lamp(self, p, yaw):
        """A street lamp with its light: the scanned one is a short garden
        lantern; made a street lamp's height, it burns 4.6 metres up."""
        self.prop("fun-out/polyhaven/street_lamp_01/street_lamp_lit.gltf", p, yaw, LAMP_SCALE)
        z = street_height(*p) + KERB
        # A stone let into the paving with an iron collar on it, bolted.
        x, y = p[0], p[1]
        self.lamps.append((x, y))
        cylinder(self.things, (x, y, z - 0.1), 0.15, 0.34, houses.M["ashlar"], sides=16, top_radius=0.31)
        cylinder(self.things, (x, y, z + 0.04), 0.07, 0.2, houses.M["iron"], sides=16, top_radius=0.17)
        for k in range(6):
            a = math.tau * k / 6
            cylinder(self.things, (x + math.cos(a) * 0.225, y + math.sin(a) * 0.225, z + 0.04), 0.045, 0.018, houses.M["iron"], sides=6)
        self.lights.append((engine((p[0], p[1], z + 3.27 * LAMP_SCALE)), (1.0, 0.72, 0.42), 16.0))

    def clear_of_doors(self, p, gap=1.3):
        return all(math.dist(p, d) > gap for d in self.doors)


def old_town(t, kits, rng, street, left, s0, s1, brick):
    """Houses shoulder to shoulder along one side of `street` from s0 to
    s1: brick blocks from the facade kits as often as `brick` says, old
    townhouses over their shops otherwise."""
    line = street.curve
    offset = (street.half + street.pave + 0.12) * (1 if left else -1)
    s = s0
    while s < s1 - 5.0:
        own = random.Random(rng.random())
        blocks = own.random() < brick
        tries = ([(own.choice([4, 5, 5, 6]) * MODULE, 12.5), (12.0, 12.5), (9.0, 12.5)] if blocks else [])
        # Where a corner leaves less room, a shallower house.
        tries += [(own.uniform(6.2, 8.8), own.uniform(9.0, 11.5)), (5.6, 9.0), (5.6, 6.5), (4.6, 5.2)]
        built = False
        for wide, deep in tries:
            if s + wide > s1 + 1.0:
                continue
            p, d, e = chord(line, s, wide, offset, left)
            frame = stands(p, d, 0.0)
            if not t.ground.free(frame, 0.15, wide - 0.15, 0.25, deep):
                continue
            z = level(frame, wide, deep)
            frame = stands(p, d, z)
            if deep == 12.5:
                kit = own.choice(kits)
                t.place.frame = frame
                body = houses.Moved(t.bodies, frame)
                units = len(ROOF["units"])
                _, deep, doors = building(kit, t.place, body, own, 0.0, int(wide / MODULE), 1, front=0.0)
                end_walls(t.place, body)
                for k in range(units, len(ROOF["units"])):
                    at, yaw = ROOF["units"][k]
                    q = frame @ Vector(at)
                    t.prop("exterior_aircon_unit", tuple(q), yaw + math.degrees(math.atan2(d[1], d[0])))
            else:
                deep, door = houses.townhouse(houses.Moved(t.houses, frame), own, wide, down=DOWN, deep=deep,
                                              shop=own.random() < (0.8 if street.name in ("main", "river north", "river south")
                                                                   else 0.45))
                doors = [door]
            for a, b in doors:
                q = frame @ Vector(((a + b) / 2, -0.8, 0.0))
                t.doors.append((q.x, q.y))
            t.ground.take(frame, 0.0, wide, 0.0, deep)
            back_yard(t, own, frame, wide, deep)
            s = e + 0.02
            built = True
            break
        if not built:
            s += 1.0


def back_yard(t, own, frame, wide, deep):
    """A yard behind a house, as deep as there's room: paved by the back
    door, fenced, with a tree or washing-line posts in some."""
    room = 0.0
    while room < 9.0 and t.ground.free(frame, 0.3, wide - 0.3, deep + 0.3, deep + room + 1.0, off=0.3):
        room += 1.0
    if room < 3.0:
        return
    b = houses.Moved(t.things, frame)
    end = deep + room - 0.2
    wood = ROOF["fence"]
    box(b, (0.2, deep, -DOWN), (wide - 0.2, deep + min(2.6, room - 0.5), -0.05), ROOF["terrace"], 0.5)
    for (a0, b0, a1, b1) in ((0.02, end - 0.05, wide - 0.02, end), (0.02, deep, 0.07, end), (wide - 0.07, deep, wide - 0.02, end)):
        fence(b, own, a0, b0, a1, b1, wood)
    t.ground.take(frame, 0.0, wide, deep, end)
    if room > 6 and own.random() < 0.6:
        q = frame @ Vector((own.uniform(1.5, wide - 1.5), end - 2.0, 0.0))
        t.prop("assets/models/valley/trees/street_%s.glb" % own.choice("ab"), (q.x, q.y), own.uniform(0, 360),
               own.uniform(0.6, 0.85), lift=-0.15)


def fence(b, own, x0, y0, x1, y1, wood):
    """A board fence filling the thin box from (x0, y0) to (x1, y1): boards
    each its own height a finger apart, rails behind and posts between."""
    along = x1 - x0 > y1 - y0
    long = x1 - x0 if along else y1 - y0

    def piece(u0, u1, lo, hi, out0, out1):
        if along:
            box(b, (x0 + u0, y0 + out0, lo), (x0 + u1, y0 + out1, hi), wood, 0.5)
        else:
            box(b, (x0 + out0, y0 + u0, lo), (x0 + out1, y0 + u1, hi), wood, 0.5)
    u = 0.0
    while u < long - 0.05:
        w = min(own.uniform(0.13, 0.17), long - u)
        high = 1.52 + own.uniform(-0.025, 0.03) - (0.3 if own.random() < 0.012 else 0.0)
        piece(u + 0.006, u + w - 0.006, -DOWN, high, 0.0, 0.022)
        u += w
    for z in (0.35, 1.2):
        piece(0.0, long, z, z + 0.08, 0.022, 0.055)
    n = max(1, int(long / 2.2))
    for k in range(n + 1):
        at = min(long * k / n, long - 0.1)
        piece(at, at + 0.1, -DOWN, 1.62, 0.02, 0.12)


def drape(t, b, frame, x0, x1, y0, y1, lift, mat):
    """A strip of paving over x0..x1, y0..y1 of `frame`, lying on the
    ground."""
    n = max(1, int(math.ceil(abs(y1 - y0) / 0.8)))
    m = max(1, int(math.ceil((x1 - x0) / 0.8)))
    rows = []
    for j in range(n + 1):
        row = []
        for i in range(m + 1):
            x, y = x0 + (x1 - x0) * i / m, y0 + (y1 - y0) * j / n
            p = frame @ Vector((x, y, 0.0))
            row.append((p.x, p.y, street_height(p.x, p.y) + lift))
        rows.append(b.add(row))
    for j in range(n):
        for i in range(m):
            a, c = rows[j] + i, rows[j + 1] + i
            # Dirt and moss creep in from its sides.
            uv = [common.ground_uv(0.3 + 0.5 * ((i + di) % m == 0), 0.85 * ((i + di) % m == 0)) for di, _ in ((0, 0), (1, 0), (1, 1), (0, 1))]
            b.face([a, a + 1, c + 1, c], uv, mat)


def suburbs(t, rng, street, left):
    """Houses in their gardens along one side of `street`: each set back
    behind a picket fence or a hedge with a path to its porch, a drive to
    its garage, a car on some, trees and flowers."""
    line = street.curve
    offset = (street.half + street.pave + 0.05) * (1 if left else -1)
    s = 5.0
    while s < line.length - 12.0:
        own = random.Random(rng.random())
        lot = own.uniform(17.5, 22.0)
        p, d, e = chord(line, s, lot, offset, left)
        frame = stands(p, d, 0.0)
        back = own.uniform(5.0, 7.0)
        if not t.ground.free(frame, 0.4, lot - 0.4, 0.5, back + 11.5, off=0.1):
            s += 1.5
            continue
        # The house stands level at its own height, dug into the slope.
        hx = 1.4 + own.uniform(0, 0.8)
        hs = []
        for q in t.ground.spots(frame, hx, hx + 13.5, back - 2.0, back + 9.0, 3.0):
            hs.append(street_height(*q))
        z = sum(hs) / len(hs) * 0.4 + max(hs) * 0.6
        here = frame @ Matrix.Translation((hx, back, z))
        wide, deep, path, garage = houses.suburb_house(houses.Moved(t.houses, here), own, down=max(1.0, z - min(hs) + 0.5))
        t.ground.take(frame, 0.0, lot, 0.0, back + 14.0 if t.ground.free(frame, 0.4, lot - 0.4, back + 11.5, back + 14.0) else
                      back + 11.5)
        b = t.things
        px = hx + path
        drape(t, b, frame, px - 0.55, px + 0.55, -0.1, back - 3.1, 0.05, ROOF["patio"])
        gates = [(px - 0.6, px + 0.6)]
        if garage is not None:
            gx = hx + garage[0]
            drape(t, b, frame, gx - 1.5, gx + 1.5, -0.1, back + garage[1], 0.04, ROOF["drive"])
            gates.append((gx - 1.6, gx + 1.6))
            if own.random() < 0.55:
                q = frame @ Vector((gx, back + garage[1] - 3.4, 0.0))
                body = own.choice(["hatch", "saloon", "suv", "van"])
                t.parked.append(((q.x, q.y), d if own.random() < 0.5 else (-d[0], -d[1])))
        front_edge(t, own, frame, lot, sorted(gates))
        gardens(t, own, frame, lot, hx, wide, back, deep, gates)
        q = frame @ Vector((px - 0.9, 0.35, 0.0))
        mailbox(t, frame, px + 0.95)
        s = e + own.uniform(0.0, 2.0)


def front_edge(t, own, frame, lot, gates):
    """A garden's edge along the pavement: a white picket fence, a clipped
    hedge or a low stone wall, open at `gates`; and down its sides."""
    style = own.choice(["picket", "picket", "hedge", "hedge", "wall", "open"])
    if style == "open":
        return
    b = t.things
    runs = []
    x = 0.15
    for a, c in gates:
        if a - x > 0.5:
            runs.append((x, a))
        x = max(x, c)
    if lot - 0.15 - x > 0.5:
        runs.append((x, lot - 0.15))

    def ground_at(x, y):
        p = frame @ Vector((x, y, 0.0))
        return p.x, p.y, street_height(p.x, p.y)

    def run(p, q):
        n = max(1, int(math.dist(p, q) / 1.0))
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n
            a = ground_at(p[0] + (q[0] - p[0]) * f0, p[1] + (q[1] - p[1]) * f0)
            c = ground_at(p[0] + (q[0] - p[0]) * f1, p[1] + (q[1] - p[1]) * f1)
            wall = houses.Wall(b, a[:2], c[:2])
            z = min(a[2], c[2])
            if style == "wall":
                wall.bar(0, wall.long, z - 0.3, max(a[2], c[2]) + 0.55, -0.15, 0.15, houses.M["stone"], 0.5)
                wall.bar(0, wall.long, max(a[2], c[2]) + 0.55, max(a[2], c[2]) + 0.63, -0.19, 0.19, houses.M["ashlar"])
            elif style == "picket":
                m = 7
                for i in range(m):
                    u = wall.long * (i + 0.5) / m
                    zz = a[2] + (c[2] - a[2]) * (i + 0.5) / m
                    s = b.add([wall.at(u - 0.04, 0.02, zz + 0.05), wall.at(u + 0.04, 0.02, zz + 0.05), wall.at(u + 0.04, 0.02, zz + 0.86),
                               wall.at(u, 0.02, zz + 0.95), wall.at(u - 0.04, 0.02, zz + 0.86)])
                    b.face([s, s + 1, s + 2, s + 3, s + 4], [(0, 0)] * 5, houses.M["trim"])
                    s = b.add([wall.at(u + 0.04, -0.005, zz + 0.05), wall.at(u - 0.04, -0.005, zz + 0.05),
                               wall.at(u - 0.04, -0.005, zz + 0.86), wall.at(u, -0.005, zz + 0.95), wall.at(u + 0.04, -0.005, zz + 0.86)])
                    b.face([s, s + 1, s + 2, s + 3, s + 4], [(0, 0)] * 5, houses.M["trim"])
                for h in (0.28, 0.68):
                    houses.beam(b, (a[0], a[1], a[2] + h), (c[0], c[1], c[2] + h), 0.03, houses.M["trim"], 4)
                houses.beam(b, (a[0], a[1], a[2] - 0.2), (a[0], a[1], a[2] + 1.05), 0.05, houses.M["trim"], 4)
    if style == "hedge":
        for a, c in runs:
            hedge(t, own, frame, (a + 0.2, 0.55), (c - 0.2, 0.55))
        return
    for a, c in runs:
        run((a, 0.2), (c, 0.2))


def hedge(t, own, frame, p, q):
    """A hedge from `p` to `q` of `frame`, of shrubs grown into each
    other."""
    n = max(1, int(math.dist(p, q) / 0.75))
    for k in range(n + 1):
        f = k / n
        w = frame @ Vector((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, 0.0))
        t.prop("shrub_04", (w.x, w.y), own.uniform(0, 360), own.uniform(0.95, 1.2), lift=-0.05)


def mailbox(t, frame, x):
    p = frame @ Vector((x, 0.45, 0.0))
    z = street_height(p.x, p.y)
    b = houses.Moved(t.things, frame @ Matrix.Translation((x, 0.45, z)))
    box(b, (-0.04, -0.04, -0.2), (0.04, 0.04, 1.02), houses.M["deck"], 1.0)
    box(b, (-0.09, -0.24, 1.02), (0.09, 0.2, 1.2), houses.M["trim"], 1.0)
    cylinder(b, (0.0, -0.24, 1.2), 0.44, 0.09, houses.M["trim"], sides=10, axis=(0, 1, 0))


def gardens(t, own, frame, lot, hx, wide, back, deep, gates):
    """Flower beds along the house, shrubs and trees about the garden."""
    def spot(x, y):
        p = frame @ Vector((x, y, 0.0))
        return (p.x, p.y)

    def clear(x, wide=0.8):
        return all(x < a - wide or x > c + wide for a, c in gates)
    x = hx + 0.4
    while x < hx + wide - 0.5:
        if clear(x) and own.random() < 0.75:
            t.prop(own.choice(["shrub_01", "shrub_02", "shrub_03", "flower_gazania", "flower_heliophila"]), spot(x, back - 0.5 - own.random() * 0.4),
                   own.uniform(0, 360), own.uniform(0.5, 0.9), lift=-0.03)
        x += own.uniform(0.8, 1.5)
    for _ in range(own.randint(1, 3)):
        x = own.uniform(1.5, lot - 1.5)
        if clear(x, 1.8):
            t.prop("assets/models/valley/trees/street_%s.glb" % own.choice("ab"), spot(x, own.uniform(1.6, max(1.7, back - 3.4))),
                   own.uniform(0, 360), own.uniform(0.7, 1.05), lift=-0.06)
    for _ in range(own.randint(1, 3)):
        p = spot(own.uniform(1.0, lot - 1.0), back + deep + own.uniform(2.0, 5.0))
        if t.town.paved(p) > 2.5 and not any(math.dist(p, q) < 3 for q in t.trees):
            t.trees.append(p)
            t.prop("assets/models/valley/trees/%s.glb" % own.choice(["beech_a", "beech_b"]), p, own.uniform(0, 360),
                   own.uniform(0.55, 0.85), lift=-0.08)


def weathered(b, mat, rng):
    """Every face of ground `mat` in builder `b` given how much weed grows
    on it and how dry it lies, by how far over the river it stands: weed
    thick at the waterline, thinning up the wall, running lower and higher
    along it."""
    from mathutils import Vector, noise
    slot = b.slot(mat)
    for i, (face, of) in enumerate(zip(b.faces, b.mats)):
        if of != slot:
            continue
        uvs = []
        for k in face:
            x, y, z = b.verts[k]
            over = z - WATER
            ragged = noise.noise(Vector((x * 0.5, y * 0.5, 1.7))) * 0.8 + noise.noise(Vector((x * 1.7, y * 1.7, z * 0.8))) * 0.5
            weed = 0.9 - max(0.0, over + ragged * 0.6) * 1.05
            seep = 0.42 * max(0.0, noise.noise(Vector((x * 0.9, y * 0.9, 9.3)))) ** 0.7
            weed = max(0.04, min(0.95, max(weed, seep if over < 3.6 else 0.05)))
            # What rain's carried down from the coping, darker in runs.
            run = noise.noise(Vector((x * 1.3, y * 1.3, z * 0.09 + 4.0))) + 0.5 * noise.noise(Vector((x * 3.1, y * 3.1, z * 0.2)))
            dry = 0.55 - 0.75 * max(0.0, run - 0.02)
            uvs.append(common.ground_uv(weed, max(-1.0, min(dry, (over - 0.35 + ragged * 0.25) * 0.8))))
        b.uvs[i] = uvs


def ladder(b, line, s, top, iron):
    """An iron ladder down the quay's wall into the water."""
    for side in (-0.2, 0.2):
        p = line.off(s + side, 0.12)[0]
        q = line.off(s + side, -0.14)[0]
        r = line.off(s + side, -0.66)[0]
        houses.beam(b, (p[0], p[1], top + 0.14), (p[0], p[1], top + 0.55), 0.02, iron, 6)
        houses.beam(b, (p[0], p[1], top + 0.55), (q[0], q[1], top + 0.5), 0.02, iron, 6)
        houses.beam(b, (q[0], q[1], top + 0.5), (r[0], r[1], WATER - 0.9), 0.02, iron, 6)
    z = WATER - 0.7
    while z < top + 0.3:
        f = (top + 0.5 - z) / (top + 0.5 - WATER + 0.9)
        away = -0.14 - 0.52 * f
        a, c = line.off(s - 0.2, away)[0], line.off(s + 0.2, away)[0]
        houses.beam(b, (a[0], a[1], z), (c[0], c[1], z), 0.013, iron, 5)
        z += 0.3


def quay(t, m):
    """The quay's stone wall down into the river with its coping, iron
    railing, mooring posts, steps to the water, and boats tied up along
    it."""
    b = MeshBuilder()
    rng = random.Random(41)
    line = Curve([(river_middle(y) - QUAY, float(y)) for y in range(-int(QUAY_REACH), int(QUAY_REACH) + 1, 4)])
    # Openings in the rail: where steps go down, and where the bridge is.
    steps = [line.nearest((river_middle(y) - QUAY, y))[1] for y in (-62.0, 27.0, 70.0)]
    bridge = line.nearest((river_middle(0) - QUAY, 0.0))[1]
    n = int(line.length / 1.0)
    top = KERB
    for k in range(n):
        s0, s1 = line.length * k / n, line.length * (k + 1) / n
        a, _ = line.off(s0, 0.0)
        c, _ = line.off(s1, 0.0)
        # Battered: its foot stands out from its head.
        a2, _ = line.off(s0, -0.55)
        c2, _ = line.off(s1, -0.55)
        rows = 14
        i = b.add([(p[0] + (q[0] - p[0]) * r / rows, p[1] + (q[1] - p[1]) * r / rows, -6.2 + (top + 6.15) * r / rows)
                   for r in range(rows + 1) for p, q in ((a2, a), (c2, c))])
        for r in range(rows):
            b.face([i + 2 * r, i + 2 * r + 1, i + 2 * r + 3, i + 2 * r + 2], [(0, 0)] * 4, m["quay"])
        wall = houses.Wall(b, a, c)
        wall.bar(0.01, wall.long - 0.01, top - 0.22, top + 0.14, -0.62, 0.12, m["kerb"], 0.8)
        mid = (s0 + s1) / 2
        if abs(mid - bridge) < 6.2 or any(abs(mid - q) < 1.7 for q in steps):
            continue
        z = top + 0.14
        houses.beam(b, wall.at(0.0, -0.25, z - 0.05), wall.at(0.0, -0.25, z + 0.98), 0.032, houses.M["iron"], 6)
        houses.ball(b, wall.at(0.0, -0.25, z + 1.02), 0.055, houses.M["iron"])
        for h, r in ((0.95, 0.022), (0.52, 0.014), (0.12, 0.014)):
            houses.beam(b, wall.at(0.0, -0.25, z + h), wall.at(wall.long, -0.25, z + h), r, houses.M["iron"], 5)
        for j in range(1, 11):
            u = wall.long * j / 11
            houses.beam(b, wall.at(u, -0.25, z + 0.12), wall.at(u, -0.25, z + 0.95), 0.009, houses.M["iron"], 4)
    # Its ends, square to the river.
    for s, side in ((0.0, -1), (line.length, 1)):
        p, d = line.off(s, 0.0)
        for k in range(3):
            q = (p[0] - 6.0 * k, p[1])
            box(b, (q[0] - 6.0, min(q[1], q[1] + side * 0.6), -6.2), (q[0] + 0.4, max(q[1], q[1] + side * 0.6), top + 0.5 - 0.1 * k), m["quay"], 0.4)
        # A buttress at the corner, where the bank comes up against it, in
        # courses that step in as it rises.
        for k in range(12):
            z = -6.2 + (top + 6.0) * k / 12
            out = 1.9 - 0.11 * k
            y0, y1 = sorted((p[1] - side * (1.3 - 0.05 * k), p[1] + side * (3.4 - 0.12 * k)))
            box(b, (p[0] - 3.0, y0, z), (p[0] + out, y1, z + (top + 6.0) / 12), m["quay"], 0.4)
        box(b, (p[0] - 3.0, min(p[1] - side * 0.9, p[1] + side * 2.3), top - 0.2), (p[0] + 0.85, max(p[1] - side * 0.9, p[1] + side * 2.3), top + 0.5), m["kerb"], 0.8)
    # Steps down to the water, cut along the wall, to a landing.
    for q in steps:
        p, d = line.off(q - 1.5, 0.0)
        w = houses.Wall(b, p, line.off(q + 1.5, 0.0)[0])
        for k in range(24):
            z = top - 0.19 * (k + 1)
            u = 1.4 + k * 0.3
            w.bar(u, u + 0.3, -6.2, z, 0.0, 1.35, m["quay"], 0.6)
        w.bar(-0.2, 1.4, -6.2, top, 0.0, 1.35, m["quay"], 0.6)
        w.bar(1.4 + 24 * 0.3, 1.4 + 24 * 0.3 + 2.4, -6.2, top - 0.19 * 24, 0.0, 1.5, m["quay"], 0.6)
    # Mooring posts, and boats lying to some.
    s = 6.0
    while s < line.length - 6:
        if abs(s - bridge) > 9 and not any(abs(s - q) < 3 for q in steps):
            p, d = line.off(s, 0.45)
            z = top + 0.14
            cylinder(b, (p[0], p[1], z - 0.1), 0.42, 0.13, houses.M["iron"], sides=12, top_radius=0.1)
            cylinder(b, (p[0], p[1], z + 0.32), 0.09, 0.17, houses.M["iron"], sides=12)
        s += 9.5
    for i, (y, away, long, _, _) in enumerate(boat.MOORED):
        q = line.nearest((river_middle(y) - QUAY, y))[1]
        p, d = line.off(q, -(away + 0.45))
        t.boats.append(((p[0], p[1]), d, long, i))
        # Its painter, up to a post on the quay.
        a = line.off(q + long * 0.3, 0.45)[0]
        c = line.off(q + long * 0.42, -(away + 0.45))[0]
        a, c = Vector((a[0], a[1], top + 0.32)), Vector((c[0], c[1], -3.66))
        slack = [a.lerp(c, k / 16) - Vector((0, 0, 0.42 * math.sin(math.pi * (k / 16) ** 1.3))) for k in range(17)]
        boat.tube(b, slack, 0.014, m["rope"], sides=6, scale=6.0)
        turns = [a + Vector((0.115 * math.cos(u), 0.115 * math.sin(u), -0.05 + 0.02 * (u / math.tau))) for u in [math.tau * k / 12 for k in range(37)]]
        boat.tube(b, turns, 0.014, m["rope"], sides=6, scale=6.0)
    # Timber piles stood against it for hulls to lie on, and iron ladders.
    s = 4.0
    k = 0
    while s < line.length - 4:
        if abs(s - bridge) > 9 and not any(-3 < s - q < 13 for q in steps):
            if k % 4 == 2:
                ladder(b, line, s, top, houses.M["iron"])
            else:
                p, d = line.off(s, -0.68)
                high = top + rng.uniform(-0.5, 0.05)
                boat.bar(b, [Vector((p[0], p[1], z)) for z in (-6.2, -4.6, -3.0, -1.4, high)], [Vector((d[0], d[1], 0))] * 5, 0.24, 0.2, m["pile"], seed=k * 1.37)
        s += 4.4
        k += 1
    weathered(b, m["quay"], rng)
    # What's seeded itself in the wall's joints: ferns where it's shaded and
    # damp, gathered in places, and a few tufts of grass under the coping.
    own = random.Random(97)
    s = 1.0
    while s < line.length - 1.0:
        s += own.uniform(0.25, 1.1)
        p, _ = line.off(s, 0.0)
        thick = noise.noise(Vector((s / 9.0, 3.1, 0.0))) + 0.5 * noise.noise(Vector((s / 2.6, 7.7, 0.0)))
        if own.random() > 0.5 + 1.3 * thick or abs(s - bridge) < 5.0 or any(-2.5 < s - q < 12.5 for q in steps):
            continue
        up = own.choice([own.uniform(1.3, 3.9), top - WATER - own.uniform(0.3, 0.6)])
        z = WATER + up
        q, _ = line.off(s, -0.55 * (top - 0.05 - z) / (top + 6.15) - 0.02)
        kind = own.random()
        if kind < 0.7:
            t.prop("fern_02", (q[0], q[1], z), own.uniform(0, 360), own.uniform(0.55, 1.1))
        else:
            t.prop("grass_medium_01", (q[0], q[1], z), own.uniform(0, 360), own.uniform(0.5, 0.9))
    # A speck of the weed, under the river's bed, carries it into the file.
    i = b.add([(line.off(9, 1)[0][0], 0, -7), (line.off(9, 1)[0][0], 0.01, -7), (line.off(9, 1)[0][0] + 0.01, 0, -7)])
    b.face([i, i + 1, i + 2], [(1, 0)] * 3, m["quay_weed"])
    return b.build("quay", smooth=lambda name: name in ("rope", "pile"))


# Where the seats of what people sit at are, across and ahead of where it
# stands, and whether each faces ahead.
BENCH_SEATS = [(-0.72, 0.0, 0.0), (-1.5, 0.0, 0.0)]
TABLE_SEATS = [(0.05, 0.61, 193.9), (-0.08, -0.56, 15.4)]


def gather(t, at, n, rng):
    """`n` people stood round `at` talking."""
    turn = rng.uniform(0, math.tau)
    group = t.company()
    out = {2: 0.52, 3: 0.66, 4: 0.82}[n]
    for k in range(n):
        a = turn + math.tau * k / n + rng.uniform(-0.18, 0.18)
        t.stand((at[0] + math.cos(a) * out, at[1] + math.sin(a) * out), (-math.cos(a), -math.sin(a)), "talk", group)


def promenade(t, m, rng):
    """Lamps, benches facing the water, plane trees and planters along the
    quay, a coffee cart and tables by it."""
    line = Curve([(river_middle(y) - QUAY, float(y)) for y in range(-int(QUAY_REACH), int(QUAY_REACH) + 1, 4)])
    bridge = line.nearest((river_middle(0) - QUAY, 0.0))[1]

    def on(s, back):
        p, d = line.off(s, back)
        return p, math.degrees(math.atan2(d[1], d[0]))
    s = 6.0
    k = 0
    while s < line.length - 4:
        if abs(s - bridge) > 9.5:
            what = k % 4
            if what == 0:
                p, yaw = on(s, 1.25)
                t.lamp(p, yaw)
            elif what in (1, 3):
                p, yaw = on(s, 1.7)
                # Its back to the street, facing the river.
                t.prop(BENCH_MODEL, p, yaw + 180.0)
                t.seats(p, yaw + 180.0, BENCH_SEATS, rng, 0.6)
            if what == 2:
                p, yaw = on(s, 4.6)
                t.prop("assets/models/valley/trees/street_%s.glb" % rng.choice("ab"), p, rng.uniform(0, 360), rng.uniform(1.0, 1.25))
                t.pits.append(p)
        s += 4.6
        k += 1
    polyhaven.unprinted_cart(CACHE)
    for y in (33, -34):
        p, d = on(line.nearest((river_middle(y) - QUAY, y))[1], 4.4)
        t.prop("fun-out/polyhaven/CoffeeCart_01/coffee_cart_plain.gltf", p, d + 90)
        for k in range(3):
            q, d2 = on(line.nearest((river_middle(y) - QUAY, y))[1] + 3.2 + k * 2.6, 3.6 + 0.5 * (k % 2))
            turn = rng.uniform(0, 360)
            t.prop("outdoor_table_chair_set_01", q, turn)
            t.seats(q, turn, TABLE_SEATS, rng, 0.7)
    # Some stop to talk, some to watch the river from the rail.
    for y, n in ((22.0, 2), (-20.0, 3), (47.0, 2), (-52.0, 2), (66.0, 3)):
        gather(t, on(line.nearest((river_middle(y) - QUAY, y))[1], 5.4)[0], n, rng)
    for y, does in ((15.5, "wait"), (25.0, "phone"), (-15.0, "wait"), (-29.0, "drink"), (52.0, "wait"), (-44.0, "phone")):
        s1 = line.nearest((river_middle(y) - QUAY, y))[1]
        q, _ = on(s1, 0.75)
        w, _ = on(s1, 0.0)
        t.stand(q, (w[0] - q[0], w[1] - q[1]), does)
    for y in (12.0, -12.0, 58.0, -58.0):
        q, d = on(line.nearest((river_middle(y) - QUAY, y))[1], 5.6)
        t.prop("planter_box_01", q, d)


def market(t, m, rng):
    """The square: rows of stalls facing each other over an aisle, a
    statue in its basin at the middle, cafe tables along its sunny side,
    trees, lamps, and the goods a market day leaves standing about."""
    b = t.things
    z = KERB
    cx, cy = 52.0, 28.0
    # Two rows by the main street, one past the statue.
    rows = [(14.0, True, [33.5, 37.2, 40.9, 44.6, 50.4, 54.1, 57.8, 61.5]), (18.2, False, [33.5, 37.2, 40.9, 44.6, 50.4, 54.1, 57.8, 61.5]),
            (36.8, True, [35.0, 38.7, 58.0, 61.7, 65.4])]
    for y, up, xs in rows:
        for x in xs:
            own = random.Random(rng.random())
            # A row's counters face the aisle: north when `up`.
            along = (-1.0, 0.0) if up else (1.0, 0.0)
            at = (x + 2.6, y) if up else (x, y)
            frame = stands(at, along, z)
            houses.stall(houses.Moved(b, frame), own)
            t.blocks.append(((x + 1.3, y + (-0.8 if up else 0.8)), 1.55))
            # Someone selling behind it, shoppers before it.
            f = 1.0 if up else -1.0
            shop = t.company()
            at = x + rng.uniform(1.0, 1.6)
            t.stand((at, y - f * 1.35), (0.0, f), "sell", shop)
            if rng.random() < 0.7:
                t.stand((at + rng.uniform(-0.25, 0.25), y + f * 0.8), (rng.uniform(-0.1, 0.1), -f), "buy", shop)
                if rng.random() < 0.45:
                    # The next in line, off to a side.
                    aside = rng.choice([-0.75, 0.75])
                    t.stand((at + aside, y + f * 1.45), (-aside * 0.5, -f), "buy", shop)
            if rng.random() < 0.5:
                t.prop(rng.choice(["wooden_crate_01", "wooden_crate_02", "wooden_crate_02", "wicker_basket_01"]),
                       (x + 2.95, y - f * rng.uniform(0.2, 1.2)), rng.uniform(0, 360))
    # The statue on its plinth, in a round stone basin of water.
    for r, z0, z1, mat in ((3.4, 0.0, 0.2, "kerb"), (3.05, 0.2, 0.62, "kerb")):
        cylinder(b, (cx, cy, z + z0 - (0.3 if z0 == 0 else 0)), z1 - z0 + (0.3 if z0 == 0 else 0), r, m[mat], sides=40)
    cylinder(b, (cx, cy, z + 0.55), 0.09, 2.75, m["basin"], sides=40)
    for k in range(40):
        a0, a1 = math.tau * k / 40, math.tau * (k + 1) / 40
        q = [(cx + math.cos(a) * r, cy + math.sin(a) * r, z + h) for a, r, h in ((a0, 3.12, 0.62), (a1, 3.12, 0.62), (a1, 3.12, 0.74), (a0, 3.12, 0.74))]
        i = b.add(q)
        b.face([i, i + 1, i + 2, i + 3], [(0, 0), (0.5, 0), (0.5, 0.1), (0, 0.1)], m["kerb"])
        q = [(cx + math.cos(a) * r, cy + math.sin(a) * r, z + 0.74) for a, r in ((a0, 2.72), (a0, 3.12), (a1, 3.12), (a1, 2.72))]
        i = b.add(q)
        b.face([i, i + 1, i + 2, i + 3], [(0, 0), (0.3, 0), (0.3, 0.5), (0, 0.5)], m["kerb"])
        q = [(cx + math.cos(a) * 2.72, cy + math.sin(a) * 2.72, z + h) for a, h in ((a1, 0.6), (a0, 0.6), (a0, 0.74), (a1, 0.74))]
        i = b.add(q)
        b.face([i, i + 1, i + 2, i + 3], [(0, 0), (0.5, 0), (0.5, 0.1), (0, 0.1)], m["kerb"])
    box(b, (cx - 0.75, cy - 1.1, z), (cx + 0.75, cy + 1.1, z + 1.9), houses.M["ashlar"], 0.5)
    box(b, (cx - 0.9, cy - 1.25, z), (cx + 0.9, cy + 1.25, z + 0.95), houses.M["ashlar"], 0.5)
    box(b, (cx - 0.85, cy - 1.2, z + 1.9), (cx + 0.85, cy + 1.2, z + 2.05), houses.M["ashlar"], 0.5)
    t.prop("horse_statue_01", (cx, cy, z + 2.05), 0.0, 9.0)
    t.blocks.append(((cx, cy), 3.5))
    # Cafe tables before the houses on the north side, a chalkboard by
    # each cafe.
    for k in range(9):
        x = 33.0 + k * 4.1
        if 46.5 < x < 50:
            continue
        for dy in (0.0, 2.3):
            turn = rng.uniform(0, 360)
            t.prop("outdoor_table_chair_set_01", (x + (0.6 if dy else 0.0), 40.4 + dy), turn)
            t.seats((x + (0.6 if dy else 0.0), 40.4 + dy), turn, TABLE_SEATS, rng, 0.55)
            t.blocks.append(((x + (0.6 if dy else 0.0), 40.4 + dy), 0.9))
    for x in (35.2, 47.0, 60.0):
        t.prop("standing_chalkboard_01", (x, 43.8), rng.uniform(-25, 25) + 180)
    for x, y in ((33.0, 27.0), (43.5, 24.0), (43.5, 32.5), (60.5, 24.0), (60.5, 32.5), (69.0, 24.5), (69.0, 33.0)):
        t.prop("assets/models/valley/trees/street_%s.glb" % rng.choice("ab"), (x, y), rng.uniform(0, 360), rng.uniform(1.0, 1.3))
        t.pits.append((x, y))
        t.blocks.append(((x, y), 0.45))
    for x, y in ((38.0, 26.5), (66.0, 28.5), (47.6, 14.0), (47.6, 38.5), (70.0, 14.0), (71.5, 40.0)):
        t.lamp((x, y), 0.0)
        t.blocks.append(((x, y), 0.4))
    for x, y, yaw in ((46.6, 25.0, 60), (46.6, 31.0, 120), (57.4, 25.0, -60), (57.4, 31.0, -120)):
        t.prop(BENCH_MODEL, (x, y), yaw)
        t.seats((x, y), yaw, BENCH_SEATS, rng, 0.85)
    for x, y, what in ((66.0, 15.5, "wine_barrel_01"), (66.9, 15.1, "wine_barrel_01"), (66.4, 16.2, "wine_barrel_01"), (31.8, 16.6, "hand_truck"),
                       (65.8, 18.6, "wooden_crate_01"), (48.9, 12.4, "wooden_crate_02"), (72.2, 36.5, "planter_box_01"),
                       (72.4, 22.0, "planter_box_01"), (72.4, 18.0, "planter_box_01"), (32.4, 38.0, "potted_plant_01")):
        t.prop(what, (x, y), rng.uniform(0, 360))
        t.blocks.append(((x, y), 0.6))
    # People talking in twos, threes and fours, and a few by themselves.
    for x, y, n in ((41.0, 30.0, 3), (63.0, 29.4, 2), (54.6, 34.6, 4), (68.2, 20.6, 3), (36.5, 32.5, 2), (70.5, 31.5, 2), (48.6, 20.4, 2)):
        gather(t, (x, y), n, rng)
    for x, y, does in ((39.0, 25.2, "phone"), (49.2, 37.6, "wait"), (71.4, 27.0, "phone"), (32.8, 24.0, "wait"), (57.2, 20.6, "drink")):
        a = rng.uniform(0, math.tau)
        t.stand((x, y), (math.cos(a), math.sin(a)), does)
    # Strings of bulbs from lamp to lamp over the stalls.
    posts = [(33.0, 10.6), (47.6, 14.0), (64.6, 10.6), (33.0, 21.6), (47.9, 21.6), (64.6, 21.6)]
    for x, y in ((33.0, 10.6), (64.6, 10.6), (33.0, 21.6), (47.9, 21.6), (64.6, 21.6)):
        houses.beam(b, (x, y, z - 0.2), (x, y, z + 4.4), 0.05, houses.M["deck"], 8)
    for a, c in ((0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5), (0, 4), (4, 2)):
        p, q = posts[a], posts[c]
        n = int(math.dist(p, q) / 0.9)
        last = None
        for k in range(n + 1):
            f = k / n
            h = z + 4.3 - 0.75 * (1 - (2 * f - 1) ** 2)
            at = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, h)
            if last is not None:
                houses.beam(b, last, at, 0.008, houses.M["iron"], 4)
            if 0 < k < n:
                houses.fruit(b, (at[0], at[1], at[2] - 0.07), 0.042, m["bulb"])
            # The light they throw, a lamp's worth for each few metres.
            if k % 6 == 3:
                t.lights.append((engine((at[0], at[1], at[2] - 0.12)), (0.3, 0.2, 0.105), 7.0))
            last = at


def furnish(t, m, rng, joints):
    """Lamps down both sides of every street by turns, trees along the
    wider pavements, crossings, lines, bins and hydrants."""
    b = t.things
    for s in t.town.streets:
        line = s.curve
        if s.pave > 0 and s.name != "bridge":
            at = 7.0
            side = 1
            while at < line.length - 5:
                if joints.clear(s.name, at, 9.0):
                    p, d = line.off(at, side * (s.half + 0.5))
                    if t.clear_of_doors(p, 1.0) and rect(p, MARKET) > 0.5 and not (s.name.startswith("river") and side < 0 and p[1] > -62 and p[1] < 62):
                        t.lamp(p, math.degrees(math.atan2(d[1], d[0])) + (90 if side > 0 else -90))
                    # A tree across from it, where there's room for one.
                    if s.pave > 2.5:
                        for sd, da in ((side, 6.5), (-side, 1.5)):
                            q, _ = line.off(at + da, sd * (s.half + 0.95))
                            prom = s.name.startswith("river") and sd < 0
                            if joints.clear(s.name, at + da, 10.0) and rect(q, MARKET) > 1.0 and not prom and t.clear_of_doors(q, 1.4):
                                t.prop("assets/models/valley/trees/street_%s.glb" % rng.choice("ab"), q, rng.uniform(0, 360),
                                       rng.uniform(0.9, 1.15))
                                t.pits.append(q)
                    if s.name in ("main", "lane") and rng.random() < 0.5:
                        q, d2 = line.off(at + 3.0, -side * (s.half + s.pave - 0.45))
                        if t.clear_of_doors(q) and joints.clear(s.name, at + 3.0, 9.0):
                            t.prop(rng.choice(["metal_trash_can", "utility_box_01", "planter_box_02", "potted_plant_02"]), q,
                                   math.degrees(math.atan2(d2[1], d2[0])) + (0 if side < 0 else 180))
                at += 13.0 if s.pave > 2.5 else 17.0
                side = -side
        if s.lined:
            at = 2.0
            while at < line.length - 3.5:
                if joints.clear(s.name, at + 1.5, 10.5):
                    streets.strip(b, line, at, at + 3.0, 0.0, 0.065, 0.028, m["line"])
                at += 7.0
        # A zebra crossing on each way into a junction.
        for along, k in joints.on[s.name]:
            if not joints.meets(k) or s.pave == 0:
                continue
            for way in (-1, 1):
                at = along + way * 9.2
                if at < 2.0 or at > line.length - 2.0 or not joints.clear(s.name, at, 6.5):
                    continue
                c = -s.half + 0.4
                while c < s.half - 0.4:
                    streets.strip(b, line, at - 1.4, at + 1.4, c + 0.25, 0.25, 0.028, m["line"])
                    c += 1.0
                t.zebras.append((s, at))
    for name, at, side in (("main", 30.0, 1), ("main", 118.0, -1), ("river south", 40.0, 1)):
        s = next(x for x in t.town.streets if x.name == name)
        p, _ = s.curve.off(at, side * (s.half + 0.55))
        t.prop("fun-out/polyhaven/fire_hydrant/fire_hydrant_aged.gltf", p, rng.uniform(0, 360))
    # Cars left along the kerbs of the quieter streets.
    for s in t.town.streets:
        if s.name in ("lane", "bridge", "country", "close", "main"):
            continue
        at = 14.0
        while at < s.curve.length - 14:
            if joints.clear(s.name, at, 15.0) and rng.random() < 0.3:
                p, d = s.curve.off(at, -(s.half - 0.35) if s.name.startswith("hill") else (s.half - 0.35))
                if s.name.startswith("hill"):
                    t.parked.append((p, d))
            at += 6.5


def greens(t, rng):
    """Trees and shrubs in what's left between the yards and gardens."""
    stood = 0
    for _ in range(9000):
        p = (rng.uniform(-226.0, 78.0), rng.uniform(-100.0, 100.0))
        if stood > 120:
            break
        if t.town.paved(p) < 2.6 or t.ground.inside(p, 1.8) or any(math.dist(p, q) < 5.5 for q in t.trees):
            continue
        t.trees.append(p)
        stood += 1
        if rng.random() < 0.72:
            t.prop("assets/models/valley/trees/%s.glb" % rng.choice(["beech_a", "beech_b", "beech_a", "beech_b", "pine_a"]), p,
                   rng.uniform(0, 360), rng.uniform(0.5, 0.95), lift=-0.08)
        else:
            t.prop(rng.choice(["shrub_01", "shrub_02", "shrub_03"]), p, rng.uniform(0, 360), rng.uniform(0.9, 1.5), lift=-0.05)


def rect(p, r):
    return streets.rect_field(p, r)


def loops(field, bounds, step=1.0):
    """The lines where `field` crosses 0 over `bounds`, each a list of
    points, the part above 0 on its right, closed ones ending where they
    start."""
    x0, x1, y0, y1 = bounds
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    v = [[field((x0 + i * step, y0 + j * step)) for i in range(nx + 1)] for j in range(ny + 1)]
    follow = {}

    def cross(a, b, fa, fb):
        t = fa / (fa - fb)
        return (round(a[0] + (b[0] - a[0]) * t, 4), round(a[1] + (b[1] - a[1]) * t, 4))
    for j in range(ny):
        for i in range(nx):
            p = [(x0 + i * step, y0 + j * step), (x0 + (i + 1) * step, y0 + j * step), (x0 + (i + 1) * step, y0 + (j + 1) * step),
                 (x0 + i * step, y0 + (j + 1) * step)]
            f = [v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]]
            outs, ins = [], []
            for k in range(4):
                a, b = f[k], f[(k + 1) % 4]
                if (a < 0) != (b < 0):
                    (outs if a < 0 else ins).append(cross(p[k], p[(k + 1) % 4], a, b))
            for a, b in zip(outs, ins):
                follow[a] = b
    lines = []
    while follow:
        starts = set(follow) - set(follow.values())
        a = next(iter(sorted(starts))) if starts else min(follow)
        line = [a]
        while line[-1] in follow:
            line.append(follow.pop(line[-1]))
        lines.append(line)
    return lines


def smoothed(line, closed, spacing=1.2, rounds=6):
    """`line` with its small jogs smoothed out, points `spacing` apart."""
    c = [0.0]
    for a, b in zip(line, line[1:]):
        c.append(c[-1] + math.dist(a, b))
    n = max(3, int(c[-1] / spacing))
    pts = []
    i = 0
    for k in range(n if closed else n + 1):
        s = c[-1] * k / n
        while i < len(c) - 2 and c[i + 1] < s:
            i += 1
        f = (s - c[i]) / max(c[i + 1] - c[i], 1e-9)
        pts.append((line[i][0] + (line[i + 1][0] - line[i][0]) * f, line[i][1] + (line[i + 1][1] - line[i][1]) * f))
    for _ in range(rounds):
        last = pts
        m = len(last)
        pts = [last[k] if not closed and k in (0, m - 1) else
               ((last[k - 1][0] + 2 * last[k][0] + last[(k + 1) % m][0]) / 4, (last[k - 1][1] + 2 * last[k][1] + last[(k + 1) % m][1]) / 4)
               for k in range(m)]
    return pts


# How far in from the kerb people walk each kind of street, and how far to
# either side of that those going each way keep.
WALKS = {"main": 2.25, "river north": 1.85, "river south": 1.85, "bridge": 1.4, "lane": 0.95, "hill north": 1.05, "hill south": 1.05,
         "close": 1.05}


def walks(t, rng):
    """The lines people walk: round every block along its pavements, both
    ways, some over the crossings to the block across; and about the
    market. Each is a list of points with the ones a road's crossed from."""
    town = t.town
    bounds = (-236.0, 108.0, -106.0, 106.0)
    routes = []
    rings = {}
    for way, off in ((1, 0.32), (-1, -0.32)):
        def field(p, off=off):
            best = 1e6
            for s in town.streets:
                if s.pave <= 0 or s.apart(p, 14.0):
                    continue
                d, _, _ = s.curve.nearest(p)
                w = WALKS[s.name] + off * (0.8 if s.pave < 2.5 else 1.5)
                best = streets.smin(best, d - s.half - w, 4.0)
            d = math.dist(p, town.circle[0]) - town.circle[1] - 1.0 - off * 0.8
            return min(best, d)
        rings[way] = []
        for line in loops(field, bounds):
            closed = math.dist(line[0], line[-1]) < 0.01
            long = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
            if long < 40 or not closed:
                continue
            pts = smoothed(line, True)
            # Kept where there's paving underfoot.
            if sum(1 for p in pts if town.paved(p) < 0.0) < 0.9 * len(pts):
                continue
            rings[way].append(pts if way > 0 else pts[::-1])
    for way in rings:
        for pts in rings[way]:
            routes.append((pts, [], sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))))
        # Over each zebra from one block's ring to the other's and back.
        for s, at in t.zebras:
            left, _ = s.curve.off(at, s.half + 1.5)
            right, _ = s.curve.off(at, -(s.half + 1.5))
            found = []
            for p in (left, right):
                best = min(((math.dist(q, p), r, i) for r, pts in enumerate(rings[way]) for i, q in enumerate(pts)), default=None)
                found.append(best)
            if None in found or found[0][0] > 3 or found[1][0] > 3 or found[0][1] == found[1][1]:
                continue
            a, c = rings[way][found[0][1]], rings[way][found[1][1]]
            i, j = found[0][2], found[1][2]
            one, two = a[i:] + a[:i], c[j:] + c[:j]
            if len(one) + len(two) > 520:
                continue
            # Over on one side of the stripes, back on the other.
            pts = one[2:-2] + two[2:-2]
            routes.append((pts, [len(one) - 5, len(pts) - 1], len(pts) * 1.2))
    # Round the market's stalls and statue.
    for pts in ([(33.0, 16.1), (63.5, 16.1), (65.2, 22.0), (62.8, 22.6), (57.0, 23.1), (46.6, 22.4), (34.5, 23.0), (31.6, 20.0)],
                [(64.5, 16.2), (34.0, 16.2), (31.5, 13.0), (31.7, 10.0), (50.0, 10.6), (66.0, 11.0)],
                [(45.2, 28.0), (47.5, 33.6), (52.0, 35.4), (57.0, 33.6), (59.0, 28.0), (57.0, 22.5), (52.0, 21.7), (47.4, 22.6)],
                [(33.5, 34.2), (45.0, 35.0), (57.0, 38.4), (71.0, 38.5), (74.0, 30.0), (73.6, 21.0), (66.8, 22.6), (62.8, 30.0), (56.0, 35.6),
                 (40.0, 33.8)]):
        ring = Curve([Vector(p) for p in pts + [pts[0]]])
        line = smoothed([tuple(p) for p in ring.pts], True)
        routes.append((line, [], ring.length))
        routes.append(([(p[0] + 0.0, p[1]) for p in line[::-1]], [], ring.length))
    # And along the promenade by the water.
    for side in (1, -1):
        y0, y1 = (9.0, 90.0) if side > 0 else (-90.0, -9.0)
        one = [(river_middle(y) - QUAY - 2.9, y) for y in [y0 + (y1 - y0) * k / 60 for k in range(61)]]
        two = [(river_middle(y) - QUAY - 3.6, y) for y in [y1 + (y0 - y1) * k / 60 for k in range(61)]]
        ring = one + two
        routes.append((smoothed(ring + [ring[0]], True, rounds=3), [], 170.0))
        routes.append((smoothed(ring + [ring[0]], True, rounds=3)[::-1], [], 170.0))
    return routes


def walk_height(t, p):
    f = t.town.fields(p)
    return street_height(*p) + (0.02 if f[0] < 0 else KERB)


def lanes(t, joints):
    """The lanes cars keep to, each from one junction's edge to the next's,
    on the right of its street, with the junctions it runs between."""
    def track_middle(x):
        return 18.0 * math.sin((x - BRIDGE[1]) / 90.0) * min(1.0, max(0.0, (x - BRIDGE[1]) / 40.0))
    by = {s.name: s for s in t.town.streets}
    track = [(float(x), track_middle(float(x))) for x in range(330, int(BRIDGE[1]), -6)] + [(BRIDGE[1], 0.0), (BRIDGE[0], 0.0), streets.CROSS]
    ways = [("main", Curve(by["main"].curve.pts[::8] + [by["main"].curve.pts[-1]] + by["country"].curve.pts[8::8]), 3.4),
            ("bridge", Curve(track), 3.4)]
    ways += [(s.name, s.curve, s.half) for s in t.town.streets if s.cars and s.name not in ("main", "bridge", "country")]
    halves = {"main": 3.6, "bridge": 3.4}
    halves.update({s.name: s.half for s in t.town.streets})
    ends = []
    out = []

    def node(p):
        for k, n in enumerate(joints.nodes):
            if math.dist(p, n) < 2.0:
                return k
        joints.nodes.append(p)
        joints.arms.append(1)
        return len(joints.nodes) - 1
    count = len(joints.nodes)
    for name, line, half in ways:
        hits = []
        for k in range(count):
            d, along, _ = line.nearest(joints.nodes[k])
            if d < 1.5 and (joints.meets(k)):
                hits.append((along, k))
        for along in (0.0, line.length):
            p = line.at(along)[0]
            if not any(abs(a - along) < 3 for a, _ in hits):
                hits.append((along, node(p)))
        hits.sort()
        for (a, ka), (c, kc) in zip(hits, hits[1:]):
            gap_a = 6.4 if joints.meets(ka) else 1.0
            gap_c = 6.4 if joints.meets(kc) else 1.0
            if c - a < gap_a + gap_c + 4:
                gap_a = gap_c = max(1.5, (c - a) / 2 - 2)
            for forward in (True, False):
                n = max(2, int((c - a - gap_a - gap_c) / 2.0))
                pts = []
                for i in range(n + 1):
                    s = a + gap_a + (c - a - gap_a - gap_c) * i / n
                    p, _ = line.off(s, -half / 2 if forward else half / 2)
                    z = land_height(*p) + 0.08 if p[0] > BRIDGE[1] else (0.0 if p[0] > BRIDGE[0] else street_height(*p) + 0.02)
                    pts.append(engine((p[0], p[1], z)))
                if not forward:
                    pts.reverse()
                out.append((ka if forward else kc, kc if forward else ka, pts))
    return out


BENCH = "legs_single,legs_double,crossbar,seat,seat_back,back_support_r,back_support_l,arm_rest_01,arm_rest_02"
BENCH_MODEL = "fun-out/polyhaven/modular_street_seating/modular_street_seating_1k.gltf#" + BENCH


def glowing(name, colour, strength):
    """A material giving off light of `colour`, as a bulb's glass does."""
    mat = common.material(name, base=(*colour, 1), roughness=0.4)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (*colour, 1)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def surfaces():
    """What the kits' buildings and the ground are made of."""
    sm = common.surface_material
    plain = common.material
    ROOF["tar"] = sm("roof_tar", "Asphalt026C", roughness=0.9, matte=True)
    # Roofs tarred at different times: one weathered grey, one darker and
    # newer, one of pale gravel.
    ROOF["tars"] = [ROOF["tar"], sm("roof_tar_new", "Asphalt026C", base=(0.65, 0.65, 0.67, 1), roughness=0.85, matte=True),
                    sm("roof_gravel", "Gravel023", base=(0.34, 0.33, 0.31, 1), roughness=1.0, matte=True)]
    ROOF["glass"] = plain("rear_glass", base=(0.08, 0.09, 0.1, 1), roughness=0.05)
    ROOF["skylight"] = plain("skylight", base=(0.12, 0.14, 0.16, 1), roughness=0.08, metallic=0.3)
    ROOF["metal"] = plain("roof_metal", base=(0.42, 0.42, 0.4, 1), roughness=0.5, metallic=0.8)
    ROOF["fence"] = sm("fence_wood", "Wood049", base=(0.72, 0.62, 0.52, 1))
    # What comes over what's laid: moss and earth in the joints of paving,
    # an older, cracked coat of asphalt through the last.
    laid, patterned, worn = common.LAID, common.PATTERNED, common.worn_material
    mossed = common.ground_material("paving_moss", "Ground037", wanted=(0.06, 0.068, 0.028), roughness=1.0)
    cracked = common.ground_material("asphalt_old", "asphalt_02", wanted=(0.115, 0.112, 0.104), roughness=0.95)
    damp = houses.M["mossed"]
    grown = laid + common.JOINTS
    ROOF["patio"] = worn("patio", "pavement_02", mossed, grown, wanted=(0.3, 0.25, 0.19))
    ROOF["terrace"] = worn("terrace", "pavement_02", mossed, common.JOINTS, wanted=(0.3, 0.25, 0.19))
    ROOF["drive"] = worn("drive", "cracked_concrete", mossed, grown, wanted=(0.25, 0.225, 0.185))
    ROOF["quoin"] = worn("quoin_stone", "grey_plaster_02", damp, 0, wanted=(0.46, 0.42, 0.34))
    ROOF["rustic"] = worn("rustic_stone", "grey_plaster_02", damp, 0, wanted=(0.24, 0.2, 0.155))
    # Red, brown and buff.
    ROOF["bricks"] = [worn("brick_red", "castle_brick_07", damp, patterned, wanted=(0.25, 0.115, 0.075)),
                      worn("brick_brown", "Bricks094", damp, patterned, wanted=(0.2, 0.135, 0.1)),
                      worn("brick_buff", "Bricks097", damp, patterned, wanted=(0.42, 0.34, 0.24))]
    ROOF["corner_plaster"] = worn("corner_plaster", "red_plaster_weathered", houses.M["bared"], 0, wanted=(0.45, 0.28, 0.2))
    ROOF["frame"] = plain("window_frame", base=(0.82, 0.8, 0.75, 1), roughness=0.45)
    ROOF["timber"] = sm("tank_timber", "WoodSiding008", base=(0.75, 0.68, 0.6, 1))
    ROOF["coping"] = worn("roof_coping", "concrete_wall_007", damp, 0, wanted=(0.38, 0.34, 0.28))
    ROOF["brick"] = worn("chimney_brick", "Bricks094", damp, patterned, wanted=(0.2, 0.135, 0.1))
    return {
        "asphalt": worn("asphalt", "asphalt_pit_lane", cracked, laid, wanted=(0.068, 0.066, 0.062), roughness=0.95),
        "kerb": worn("kerb", "grey_plaster_02", damp, 0, wanted=(0.33, 0.3, 0.255)),
        "paving": worn("paving", "cobblestone_pavement", mossed, grown, wanted=(0.21, 0.185, 0.155)),
        "slabs": worn("slabs", "concrete_pavement", mossed, grown + patterned, wanted=(0.26, 0.235, 0.195)),
        "flags": worn("flags", "pavement_02", mossed, grown, wanted=(0.29, 0.245, 0.19)),
        "cobbles": worn("cobbles", "cobblestone_01", mossed, grown, wanted=(0.17, 0.152, 0.12)),
        "setts": worn("setts", "cobblestone_square", mossed, grown, wanted=(0.25, 0.22, 0.17)),
        "quay": common.ground_material("quay_stone", "large_sandstone_blocks_01", base=(0.74, 0.72, 0.72, 1), roughness=0.9),
        "quay_weed": common.ground_material("quay_weed", "Ground037", base=(0.13, 0.155, 0.10, 1), roughness=0.7),
        "pile": boat.wood("pile", "rough_wood", (0.42, 0.38, 0.33, 1), 0.9, turn=True),
        "rope": common.surface_material("rope", "ThatchedRoof001A", base=(0.80, 0.70, 0.52, 1), matte=True, roughness=0.95),
        "basin": plain("basin_water", base=(0.02, 0.05, 0.05, 1), roughness=0.04),
        "bulb": glowing("string_bulb", (1.0, 0.68, 0.34), 7.0),
        "line": worn("road_line", "white_plaster_rough_01", cracked, laid, wanted=(0.56, 0.54, 0.48), roughness=0.75),
    }


def soft(name):
    """Which materials are shaded round: fruit, flowers, leaves, boats and
    the ground, which curves; what's built has edges."""
    return name.startswith(("goods_", "leaves", "bloom", "asphalt", "paving", "slabs", "flags", "cobbles", "setts"))


def pits(t):
    """A bed of earth in the paving round each street tree's foot, heaped up
    to its roots and grown over with grass and moss, stones set on edge
    round it."""
    b = t.things
    soil = common.ground_material("soil", "brown_mud_leaves_01", wanted=(0.085, 0.068, 0.036), roughness=1.0)
    rng = random.Random(97)
    half, n = 0.68, 8
    for (x, y) in t.pits:
        z = street_height(x, y) + KERB
        b2 = houses.Moved(b, Matrix.Translation((x, y, z)))
        rows = []
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = -half + 2 * half * i / n, -half + 2 * half * j / n
                heap = max(0.0, 1.0 - math.hypot(u, v) / 0.8)
                rows.append((u, v, 0.012 + 0.11 * heap ** 1.3 + 0.018 * rng.random() * (0 < i < n and 0 < j < n)))
        k = b2.add(rows)
        for j in range(n):
            for i in range(n):
                a = k + j * (n + 1) + i
                b2.face([a, a + 1, a + n + 2, a + n + 1],
                        [((x + u) * 0.5, (y + v) * 0.5) for u, v in ((i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n))],
                        soil)
        # Setts on edge, each its own length and height.
        for turn in range(4):
            side = houses.Moved(b2, Matrix.Rotation(turn * math.pi / 2, 4, "Z"))
            u = -half - 0.1
            while u < half:
                long = min(rng.uniform(0.16, 0.3), half + 0.1 - u)
                if long > 0.04:
                    box(side, (u + 0.006, -half - 0.1 + rng.uniform(-0.008, 0.008), -0.12), (u + long - 0.006, -half + 0.0, rng.uniform(0.022, 0.05)), t.stone, 1.0)
                u += long
        for _ in range(rng.randint(3, 5)):
            a, r = rng.uniform(0, math.tau), rng.uniform(0.32, 0.6)
            t.prop(rng.choice(["grass_medium_01", "grass_medium_02", "grass_medium_01", "nettle_plant"]), (x + math.cos(a) * r, y + math.sin(a) * r),
                   rng.uniform(0, 360), rng.uniform(0.28, 0.5), lift=KERB + 0.01)


def settled(b, spots, reach=1.7):
    """Dirt washed out over the paving of ground `b` round each of `spots`,
    and moss with it, so what stands there looks to have stood long."""
    cells = {}
    for x, y in spots:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                cells.setdefault((int(x // 2) + i, int(y // 2) + j), []).append((x, y))
    laid = {i for i, m in enumerate(b.materials) if common.WORN.get(m.name, (None, 0))[1] & common.LAID}
    for f, (face, slot) in enumerate(zip(b.faces, b.mats)):
        if slot not in laid:
            continue
        uvs = []
        for k, (worn, clean) in zip(face, b.uvs[f]):
            x, y, _ = b.verts[k]
            near = min([math.dist((x, y), p) for p in cells.get((int(x // 2), int(y // 2)), ())] or [9.0])
            much = max(0.0, 1.0 - near / reach)
            uvs.append((min(1.0, worn + 0.5 * much), min(clean, 1.0 - 0.8 * much)))
        b.uvs[f] = uvs


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(out_dir, exist_ok=True)
    common.reset()
    rng = random.Random(23)
    if sys.argv[-1] == "quay":
        houses.materials()
        # What it has placed on it is in town.toml already.
        t = types.SimpleNamespace(boats=[], prop=lambda *_: None)
        export_quay(quay(t, surfaces()), out_dir)
        return
    kits = [apartments(), factory()]
    ROOF["escape"] = import_kit("modular_fire_escape")
    # The factory kit's brick is one part of a sheet of its pieces' faces,
    # which tiled across a whole wall shows the rest of the sheet: bodies
    # are built in a brick that tiles.
    kits[1].plaster = common.surface_material("body_brick", "Bricks059", scale=(1.5, 1.5), base=(0.78, 0.52, 0.44, 1))
    houses.materials()
    m = surfaces()
    houses.goods_materials()
    town = streets.Town(QUAY_REACH)
    joints = streets.Junctions(town.streets)
    t = Builder(town)
    t.parked, t.boats, t.pits, t.zebras, t.blocks, t.standing, t.trees, t.lamps = [], [], [], [], [], [], [], []
    t.companies = 0
    by = {s.name: s for s in town.streets}
    ground = MeshBuilder()
    m["verge"] = m["asphalt"]
    streets.lay(town, ground, m, (-462.0, 104.0, -100.0, 100.0))
    # The square's houses first: the town hall down its west side, then a
    # row along the north.
    frame = stands((29.8, 10.5), (0.0, 1.0), KERB)
    wide, deep = houses.town_hall(houses.Moved(t.houses, frame), random.Random(3))
    t.ground.take(frame, 0.0, wide, 0.0, deep)
    # What's heard from where: the bell in the hall's tower, the market
    # and the water in the statue's basin.
    bell = frame @ Vector((wide / 2, 2.5, 21.0))
    t.sounds = [("bell", tuple(bell), 16.0, 0.8), ("market", (49.0, 17.0, 1.6), 9.0, 0.34), ("fountain", (52.0, 28.0, 0.8), 2.2, 0.5)]
    x = 30.5
    while x < 72.0:
        own = random.Random(rng.random())
        w = own.uniform(5.8, 8.2)
        frame = stands((x, 45.15), (1.0, 0.0), KERB)
        if t.ground.free(frame, 0.1, w - 0.1, 0.3, 10.0):
            deep, door = houses.townhouse(houses.Moved(t.houses, frame), own, w, down=DOWN, shop=True, floors=own.choice([3, 3, 4]))
            t.ground.take(frame, 0.0, w, 0.0, deep)
            t.doors.append((x + (door[0] + door[1]) / 2, 44.4))
            back_yard(t, own, frame, w, deep)
        x += w + 0.02
    # The old town, street by street: brick up the main street, stone and
    # stucco by the river and down the lanes.
    for name, brick, s0, s1 in (("main", 0.62, 4.0, 142.0), ("river north", 0.0, 4.0, 1e3), ("river south", 0.12, 4.0, 1e3),
                                ("lane", 0.3, 4.0, 1e3), ("hill north", 0.0, 4.0, 24.0)):
        s = by[name]
        for left in (True, False):
            old_town(t, kits, rng, s, left, s0, min(s1, s.curve.length - 4.0), brick)
    for name in ("main", "hill north", "hill south", "close"):
        s = by[name]
        for left in (True, False):
            suburbs(t, rng, s, left)
    waterside = quay(t, m)
    promenade(t, m, rng)
    market(t, m, rng)
    furnish(t, m, rng, joints)
    greens(t, rng)
    t.stone = m["kerb"]
    pits(t)
    settled(ground, t.pits + t.lamps)
    built = [ground.build("street", smooth=soft), t.bodies.build("bodies", smooth=False), t.houses.build("houses", smooth=soft),
             t.things.build("things", smooth=soft)]
    # The kits' unplaced pieces go before export.
    for pieces in [k.pieces for k in kits] + [ROOF["escape"]]:
        for o in pieces.values():
            bpy.data.objects.remove(o)
    common.export(os.path.join(out_dir, "town.glb"), [("glass", "window"), ("shop_window", "window")], built + t.place.objects)
    export_quay(waterside, out_dir)
    built.append(waterside)
    clear = cleared(t, [o for o in built if not o.name.startswith("street")] + t.place.objects)
    clear.save(os.path.join(out_dir, "clear.png"))
    routes = []
    for line, crosses, long in walks(t, rng):
        moved = clear.route(line)
        if moved is None:
            print("NO WAY round a line near", [round(v) for v in line[0]])
            continue
        # The points a road's crossed from are the ones nearest where they
        # were.
        kept = [min(range(len(moved)), key=lambda i: math.dist(moved[i], line[c])) for c in crosses]
        routes.append((moved, kept, long))
    write(t, out_dir, rng, lanes(t, joints), routes, clear)
    print("TOWN", len(t.place.objects), "pieces", len(t.props), "props", len(t.standing), "standing", len(t.parked), "parked",
          len(t.ground.taken), "lots")


def export_quay(quay, out_dir):
    common.export(os.path.join(out_dir, "quay.glb"), [], [quay], ground={"quay_stone": "quay_weed", "quay_weed": "quay_weed"})


# How much room the things placed about the streets take, by a word in
# their model's name.
ROOM = [("street_lamp", 0.3), ("fire_hydrant", 0.3), ("street_a", 0.5), ("street_b", 0.5), ("trash_can", 0.5), ("utility_box", 0.55)]


def cleared(t, objects):
    """Where people have room to walk: on the paving, clear of all that's
    built and placed on it."""
    ground = clearing.Clearing((-240.0, 110.0, -106.0, 106.0))
    floor = ground.spread(lambda p: street_height(*p) + KERB)
    ground.solid |= ground.spread(t.town.paved) > 0.05
    for lot in t.ground.taken:
        ground.slab(*lot)
    ground.build(clearing.corners(objects), floor)
    for at, radius in t.blocks:
        ground.round(at, radius)
    for model, at, yaw, scale in t.props:
        if BENCH in model:
            # It stands off to a side of its own origin.
            for x in (-0.45, -1.15, -1.85):
                a = math.radians(yaw)
                ground.round((at[0] + x * math.cos(a), -at[2] + x * math.sin(a)), 0.42)
            continue
        for word, room in ROOM:
            if word in model:
                ground.round((at[0], -at[2]), room)
    ground.measure()
    return ground


def write(t, out_dir, rng, roads, routes, clear):
    lines = ["# Where `ww valley` places what scripts/blender/town.py made.", ""]
    for model, at, yaw, scale in t.props:
        lines += ["[[prop]]", 'model = "%s"' % model, "at = [%s, %s, %s]" % at, "turn = [0.0, %s, 0.0]" % round(yaw, 2),
                  "scale = %s" % round(scale, 3), "solid = false", ""]
    for at, colour, reach in t.lights:
        lines += ["[[light]]", "at = [%s, %s, %s]" % at, "color = [%s, %s, %s]" % colour, "range = %s" % reach, ""]
    for (p, d, long, i) in t.boats:
        stern, bow, widths = boat.Hull(long).widths()
        lines += ["[[boat]]", 'model = "assets/models/valley/boat_%d.glb"' % i,
                  "at = [%s, %s, %s]" % engine((p[0], p[1], 0.0)), "turn = %s" % round(math.degrees(math.atan2(d[1], d[0])), 2),
                  "stern = %.3f" % stern, "bow = %.3f" % bow, "widths = [%s]" % ", ".join("%.3f" % w for w in widths), ""]
    for (p, d) in t.parked:
        lines += ["[[parked]]", "at = [%s, %s, %s]" % engine((p[0], p[1], street_height(*p) + 0.03)),
                  "facing = [%s, %s, %s]" % engine((d[0], d[1], 0.0)), ""]
    for a, c, pts in roads:
        lines += ["[[lane]]", "from = %d" % a, "to = %d" % c, "points = [%s]" % ", ".join("[%s, %s, %s]" % p for p in pts), ""]
    # As many on each route as its length has room for.
    person = 0
    for pts, crosses, long in routes:
        if long > 20 and len(pts) >= 4:
            lines += ["[[walk]]", "length = %s" % round(long, 1), "crosses = [%s]" % ", ".join(str(c) for c in crosses),
                      "points = [%s]" % ", ".join("[%s, %s, %s]" % engine((p[0], p[1], walk_height(t, p))) for p in pts), ""]
    for (p, d, does, company) in t.standing:
        n = math.hypot(*d)
        lines += ["[[stand]]", "at = [%s, %s, %s]" % engine((p[0], p[1], walk_height(t, p))),
                  "facing = [%s, %s, %s]" % engine((d[0] / n, d[1] / n, 0.0)), 'does = "%s"' % does, "company = %d" % company, ""]
    for name, at, near, volume in t.sounds:
        lines += ["[[sound]]", 'name = "%s"' % name, "at = [%s, %s, %s]" % engine(at), "near = %s" % near, "volume = %s" % volume, ""]
    lines += ["[clear]", 'map = "clear.png"', "corner = [%s, %s]" % clear.corner(), "cell = %s" % clearing.CELL, ""]
    for (p, r) in t.blocks:
        lines += ["[[block]]", "at = [%s, %s, %s]" % engine((p[0], p[1], 0.0)), "radius = %s" % r, ""]
    open(os.path.join(out_dir, "town.toml"), "w", newline="\n").write("\n".join(lines))


main()
