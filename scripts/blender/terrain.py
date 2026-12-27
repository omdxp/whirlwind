# The lie of the valley's land, shared by the scripts that build on it:
# where the river runs and how deep its channel is cut, the stone quay the
# town stands on along it, how the ground climbs from there through the
# town to its suburbs, and the hills all round. Points are (x, y) in
# metres, x east and y north.
import math

from mathutils import Vector, noise

# The river's middle where the bridge crosses it, and the bridge's ends.
RIVER_X = 108.0
BRIDGE = (RIVER_X - 20.0, RIVER_X + 20.0)
# How far the river's bed and banks reach from its middle, and the
# water's height.
BED = 8.0
BANK = 22.0
WATER = -4.2
# The town's quay: how far its wall stands from the river's middle, how
# far up and down the river it runs, and the bed before it.
QUAY = 17.0
QUAY_REACH = 96.0
QUAY_BED = -5.4
# The land's extent, west to east then south to north.
LAND = (-458.0, 640.0, -520.0, 520.0)
# The town's extent, where the ground lies smooth enough to build on.
TOWN = (-236.0, 84.0, -104.0, 104.0)
FOREST_X = 128.0
ROAD_HALF = 3.4


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def river_middle(y):
    """The river's middle along x, where it crosses y."""
    return RIVER_X + 11.0 * math.sin(y / 75.0) + 4.0 * math.sin(y / 23.0)


def climb(x, y):
    """How far the town's ground stands over its quay at (x, y): level by
    the river, then up through the streets to the suburbs, rolling a
    little on the way."""
    up = smooth((4.0 - x) / 250.0)
    return up * 17.0 + smooth((-20.0 - x) / 60.0) * 1.3 * noise.noise(Vector((x / 70.0, y / 70.0, 6.4)))


def valley_height(x, y):
    """The valley's floor and hills at (x, y), as though no river ran
    through."""
    far = abs(y - 10.0)
    rise = smooth((far - 120.0) / 330.0)
    hills = 60.0 + 50.0 * noise.noise(Vector((x / 380.0, y / 380.0, 0.3)))
    # The forest's floor rolls gently; the town's lies smooth.
    roll_in = max(0.0, min(1.0, (x - FOREST_X) / 60.0)) + max(0.0, min(1.0, (far - 40.0) / 60.0))
    out_of_town = max(TOWN[0] - x, x - TOWN[1], TOWN[2] - y, y - TOWN[3])
    roll_in = min(roll_in, max(0.0, min(1.0, out_of_town / 30.0)))
    roll = 2.2 * noise.noise(Vector((x / 55.0, y / 55.0, 1.7))) * min(roll_in, 1.0)
    return rise * hills + roll + climb(x, y)


def on_quay(y):
    """How far the quay stands at y along the river: 1 along the town, 0
    where the bank is the river's own."""
    return 1.0 if abs(y) < QUAY_REACH else 0.0


def land_height(x, y):
    """The land's height at (x, y): the valley, cut by the river's channel,
    walled along the town's quay, and banked up to the bridge's far end."""
    h = valley_height(x, y)
    out = x - river_middle(y)
    d = abs(out)
    if d < BED:
        h = -5.6 + 0.9 * (d / BED) ** 2
    elif out < 0 and on_quay(y):
        # Straight up to the quay's wall; the jump from bed to street lies
        # under its paving.
        if d < QUAY + 4.5:
            return QUAY_BED + 0.35 * noise.noise(Vector((x / 5.0, y / 5.0, 2.0)))
    elif d < BANK + max(0.0, h - 2.0) * 1.6:
        # Wider where it cuts through higher ground, so its sides are
        # slopes there and not cliffs.
        t = smooth((d - BED) / (BANK + max(0.0, h - 2.0) * 1.6 - BED))
        h = min(h, -4.7 + (h + 4.7) * t)
    # Earth banked up to carry the road onto the bridge's far end.
    into = BRIDGE[1] - x
    if into < 4.0 and abs(y) < ROAD_HALF + 14:
        fill = -0.05 - max(0.0, abs(y) - ROAD_HALF - 2) * 0.55 - max(0.0, into) * 0.9 - max(0.0, -into - 4) * 0.4
        h = max(h, fill)
    return h - 0.02


def worn(x, y):
    """The land's height at (x, y) as it is up close: along the river its
    banks slumped and undercut, bars and hollows in its cobbles, and humps
    in the grass over them."""
    h = land_height(x, y)
    off = x - river_middle(y)
    if off < 0 and on_quay(y):
        return h
    into = BRIDGE[1] - x
    if abs(y) < ROAD_HALF + 16 and into < 12.0:
        return h
    d = abs(off)
    near = smooth((BANK + 9.0 - d) / 9.0)
    p = Vector((x, y, 0.0))
    # Bars and pools along the bed, and stones' worth of lumps on them.
    h += near * (0.16 * noise.noise(p / 7.0 + Vector((0, 0, 4.0))) + 0.055 * noise.noise(p / 1.3))
    over = h - WATER
    if over > 0.1 and d < BANK + 6:
        # A lip where floods have bitten into the turf: the slope steepens
        # just over the cobbles, by more in some places than others.
        bite = max(0.0, 0.5 + 0.9 * noise.noise(p / 11.0 + Vector((0, 0, 9.0))))
        edge = 0.75 + 0.35 * noise.noise(p / 6.0 + Vector((0, 0, 2.0))) + 0.12 * noise.noise(p / 1.1 + Vector((0, 0, 6.0)))
        h += near * bite * (0.62 * smooth((over - edge) / 0.3) - 0.3 * smooth((over - 0.2) / 0.6))
    h += near * smooth((over - 0.8) / 0.8) * 0.1 * noise.noise(p / 0.9 + Vector((0, 0, 1.0)))
    return h


def street_height(x, y):
    """The height streets and lots are laid at: the land's, but level with
    the quay out over its made ground to the wall."""
    if x > 40.0:
        return 0.0
    return valley_height(x, y)
