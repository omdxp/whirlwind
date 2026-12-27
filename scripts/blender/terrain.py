# The lie of the valley's land, shared by the scripts that build on it:
# where the river runs and how deep its channel is cut, the stone quay the
# town stands on along it, how the ground climbs from there through the
# town to its suburbs, and the mountains all round, which are the Alps'
# own (alps.py). Points are (x, y) in
# metres, x east and y north.
import bisect
import math

import alps
from mathutils import Vector, noise

# The river's middle where the bridge crosses it, and the bridge's ends.
RIVER_X = 108.0
BRIDGE = (RIVER_X - 20.0, RIVER_X + 20.0)
# How far the river's bed and banks reach from its middle, and the
# water's height.
BED = 8.0
BANK = 22.0
CUT_MOST = 70.0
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


# Past here it's in the lake.
RIVER_ENDS = -2860.0
# Past the town the river winds as it will: its middle along x by y, up the
# valley as the Reuss runs, then down over the plain to the lake.
WINDS_FROM = 150.0
WINDS = ((-3400, 190), (-2900, 200), (-2680, 190), (-2500, 200), (-2330, 280), (-2160, 330), (-1990, 260), (-1820, 110),
         (-1650, 0), (-1480, 20), (-1320, 130), (-1150, 300), (-980, 380), (-800, 300), (-620, 130), (-450, 30), (-300, 60),
         (300, 170), (440, 330), (620, 485), (820, 439), (1020, 402), (1220, 444), (1420, 539), (1620, 542), (1820, 524),
         (1920, 552), (2020, 494), (2120, 406), (2320, 354), (2520, 386), (2620, 430), (2720, 388), (2820, 222), (2920, 142),
         (3120, 73), (3320, -18), (3420, -62), (3520, -52), (3620, 35), (3720, 71), (3920, 35), (4020, 14), (4220, 43),
         (4420, 82), (4620, 108), (4900, 120))


def by_the_town(y):
    return RIVER_X + 11.0 * math.sin(y / 75.0) + 4.0 * math.sin(y / 23.0)


_KNOTS = sorted(WINDS + tuple((y, by_the_town(y)) for y in (-WINDS_FROM - 20, -WINDS_FROM, WINDS_FROM, WINDS_FROM + 20)))
_YS = [y for y, _ in _KNOTS]


def river_middle(y):
    """The river's middle along x, where it crosses y."""
    if abs(y) <= WINDS_FROM:
        return by_the_town(y)
    i = max(1, min(bisect.bisect_right(_YS, y) - 1, len(_KNOTS) - 3))
    (ya, a), (y0, b), (y1, c), (yb, d) = _KNOTS[i - 1:i + 3]
    h = y1 - y0
    u = max(0.0, min(1.0, (y - y0) / h))
    # As fast across at each point as the line through its neighbours.
    before, after = (c - a) / (y1 - ya) * h, (d - b) / (yb - y0) * h
    return ((2 * u ** 3 - 3 * u * u + 1) * b + (u ** 3 - 2 * u * u + u) * before + (3 * u * u - 2 * u ** 3) * c +
            (u ** 3 - u * u) * after)


def river_off(x, y):
    """How far (x, y) is from the river's middle, below 0 on the town's side:
    square across it where it winds, and less where it's grown wider, so its
    banks lie at one distance all along."""
    off = x - river_middle(y)
    past = abs(y) - WINDS_FROM
    if past <= 0.0:
        return off
    lean = (river_middle(y + 2.0) - river_middle(y - 2.0)) / 4.0
    square = 1.0 / math.sqrt(1.0 + lean * lean)
    grown = 1.0 + 0.45 * smooth(past / 900.0)
    return off * (1.0 + (square / grown - 1.0) * smooth(past / 90.0))


def climb(x, y):
    """How far the town's ground stands over its quay at (x, y): level by
    the river, then up through the streets to the suburbs, rolling a
    little on the way."""
    up = smooth((4.0 - x) / 250.0)
    return up * 17.0 + smooth((-20.0 - x) / 60.0) * 1.3 * noise.noise(Vector((x / 70.0, y / 70.0, 6.4)))


# Where the land lies as the town needs it, giving way to the survey's
# mountains and plain over so many metres round it: further to the west,
# where its suburbs stand on a terrace.
OURS = (-262.0, 126.0, -118.0, 118.0)
GIVES_WAY = 170.0
GIVES_WAY_WEST = 340.0


def valley_height(x, y):
    """The valley's floor and its walls at (x, y), as though no river ran
    through."""
    out = math.hypot(max((OURS[0] - x) * GIVES_WAY / GIVES_WAY_WEST, 0.0, x - OURS[1]), max(OURS[2] - y, 0.0, y - OURS[3]))
    # The town's lies smooth; round it the floor rolls gently.
    out_of_town = max(TOWN[0] - x, x - TOWN[1], TOWN[2] - y, y - TOWN[3])
    far = abs(y - 10.0)
    roll_in = max(0.0, min(1.0, (x - FOREST_X) / 60.0)) + max(0.0, min(1.0, (far - 40.0) / 60.0))
    roll_in = min(roll_in, 1.0, max(0.0, min(1.0, out_of_town / 30.0)))
    roll = 2.2 * noise.noise(Vector((x / 55.0, y / 55.0, 1.7))) * roll_in
    theirs = smooth(out / GIVES_WAY)
    if theirs == 0.0:
        return roll + climb(x, y)
    # Only what's level is given a roll of its own.
    there = alps.height(x, y)
    flat = 1.0 - smooth((abs(there) - 4.0) / 10.0)
    return (roll + climb(x, y)) * (1.0 - theirs) + (there + 0.7 * roll * flat) * theirs


def on_quay(y):
    """How far the quay stands at y along the river: 1 along the town, 0
    where the bank is the river's own."""
    return 1.0 if abs(y) < QUAY_REACH else 0.0


def cut_wide(h):
    """How much wider the river's cut is through ground `h` high, so its sides
    are slopes and not cliffs; no more than so far, where they're a
    mountain's own."""
    return min(max(0.0, h - 2.0) * 1.6, CUT_MOST)


def land_height(x, y):
    """The land's height at (x, y): the valley, cut by the river's channel,
    walled along the town's quay, and banked up to the bridge's far end."""
    h = valley_height(x, y)
    if y < RIVER_ENDS:
        return h - 0.02
    out = river_off(x, y)
    d = abs(out)
    # Deeper out of sight of its bed, where the land's drawn too coarsely to
    # hold a shallow one under its water.
    deeper = 5.0 * smooth((abs(y) - 420.0) / 260.0)
    if d < BED + 0.5 * deeper:
        h = min(h, -5.6 - deeper + 0.9 * (d / BED) ** 2)
    elif out < 0 and on_quay(y):
        # Straight up to the quay's wall; the jump from bed to street lies
        # under its paving.
        if d < QUAY + 4.5:
            return QUAY_BED + 0.35 * noise.noise(Vector((x / 5.0, y / 5.0, 2.0)))
    elif d < BANK + cut_wide(h):
        # Wider where it cuts through higher ground, so its sides are
        # slopes there and not cliffs.
        t = smooth((d - BED) / (BANK + cut_wide(h) - BED))
        h = min(h, -4.7 - deeper + (h + 4.7 + deeper) * t)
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
    off = river_off(x, y)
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
