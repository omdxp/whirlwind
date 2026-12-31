# The valley floor's farmland: meadows in blocks, each laid out its own way
# along the valley, its strips mown, drying as hay, grazed or left to grow
# on their own days, with tracks between the blocks and trees along some of
# them. Everything is worked out from where a point lies, so the ground's
# mesh, the mountains' pictures and the trees agree. Points are (x, y) in
# metres, as in terrain.py, and may be arrays.
import numpy as np

# How far apart the blocks' middles are, how wide a strip of one is and how
# long, and how wide the tracks between them, all in metres.
BLOCK = 390.0
STRIP = (34.0, 74.0)
LONG = (130.0, 270.0)
TRACK = 1.7
# How wide a mower cuts, there and back.
SWATH = 7.0

# What a strip may be, how many in a hundred are, how dry its grass is, and
# how light against grass that dry.
MOWN, HAY, GRAZED, TALL, CORN, PLOUGHED = range(6)
SHARE = (30, 14, 22, 24, 6, 4)
DRY = np.array([0.3, 0.95, 0.38, 0.06, 1.0, 0.7], np.float32)
LIGHT = np.array([1.32, 1.3, 0.98, 0.72, 1.25, 0.6], np.float32)


def chance(a, b, k):
    """A number from 0 to 1 of whole numbers `a` and `b`'s own, another for
    each `k`."""
    h = (np.asarray(a).astype(np.int64) * 374761393 + np.asarray(b).astype(np.int64) * 668265263 + k * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2654435769) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFFFF).astype(np.float64) / 0xFFFFFF


class Farmland:
    """What the farmland is at every one of the points `x`, `y`: `kind` of
    strip, how far in from its edge, `along` the way it's mown, how far
    `off` the nearest track, which `block` and `strip` it's in, and the
    block `beside` it over that track."""

    def __init__(self, x, y):
        x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
        # Edges bend a little, as they were walked and not ruled.
        wx = x + 7.0 * np.sin(y / 83.0) + 3.0 * np.sin(y / 31.0 + x / 67.0)
        wy = y + 7.0 * np.sin(x / 91.0 + 1.3) + 3.0 * np.sin(x / 37.0 - y / 59.0)
        ci, cj = np.floor(wx / BLOCK).astype(np.int64), np.floor(wy / BLOCK).astype(np.int64)
        first = np.full(x.shape, 1e18)
        second = np.full(x.shape, 1e18)
        at = [np.zeros(x.shape) for _ in range(4)]
        own = [np.zeros(x.shape, np.int64) for _ in range(4)]
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                i, j = ci + di, cj + dj
                sx = (i + 0.18 + 0.64 * chance(i, j, 1)) * BLOCK
                sy = (j + 0.18 + 0.64 * chance(i, j, 2)) * BLOCK
                d = (wx - sx) ** 2 + (wy - sy) ** 2
                nearer = d < first
                runner = nearer | (d < second)
                second = np.where(nearer, first, np.where(runner, d, second))
                # The nearest block's middle, and the next one's, for how far
                # off the line between them it is.
                at[2], at[3] = (np.where(nearer, a, np.where(runner, s, b)) for a, b, s in ((at[0], at[2], sx), (at[1], at[3], sy)))
                at[0], at[1] = np.where(nearer, sx, at[0]), np.where(nearer, sy, at[1])
                own[2], own[3] = (np.where(nearer, a, np.where(runner, s, b)) for a, b, s in ((own[0], own[2], i), (own[1], own[3], j)))
                own[0], own[1] = np.where(nearer, i, own[0]), np.where(nearer, j, own[1])
                first = np.where(nearer, d, first)
        apart = np.hypot(at[2] - at[0], at[3] - at[1]) + 1e-6
        self.off = (second - first) / (2 * apart)
        i, j, *self.beside = own
        self.block = (i, j)
        # Most run across the valley's length from its river, some along it.
        turn = np.radians(-19.0 + 90.0 * (chance(i, j, 3) < 0.34) + 24.0 * (chance(i, j, 4) - 0.5))
        u = np.cos(turn) * wx + np.sin(turn) * wy
        v = np.cos(turn) * wy - np.sin(turn) * wx
        wide = STRIP[0] + (STRIP[1] - STRIP[0]) * chance(i, j, 5)
        row = np.floor(v / wide).astype(np.int64)
        long = LONG[0] + (LONG[1] - LONG[0]) * chance(i * 7 + row, j, 6)
        shift = u / long + chance(row, i * 13 + j, 7)
        column = np.floor(shift).astype(np.int64)
        self.strip = (i * 8191 + row, j * 8191 + column)
        self.across = (v / wide - row) * wide
        self.along = (shift - column) * long
        self.edge = np.minimum(np.minimum(self.across, wide - self.across), np.minimum(self.along, long - self.along))
        self.edge = np.minimum(self.edge, self.off - TRACK)
        draw = chance(*self.strip, 8) * 100.0
        self.kind = np.searchsorted(np.cumsum(SHARE), draw, side="right").clip(0, 5)

    def dry(self):
        """How dry the grass is, 0 lush to 1 parched, strip by strip, in
        greener rims where the mower doesn't reach."""
        own = DRY[self.kind] + 0.2 * (chance(*self.strip, 9) - 0.5)
        rim = np.clip((self.edge - 0.4) / 1.6, 0.0, 1.0)
        return np.clip(0.18 + (own - 0.18) * rim, 0.0, 1.0)

    def light(self):
        """How light it is against grass as dry: striped where it's mown,
        in rows where hay lies or corn's drilled."""
        own = LIGHT[self.kind] * (1.0 + 0.16 * (chance(*self.strip, 10) - 0.5))
        # A mower lays the grass away and then towards, so it's light and
        # dark by turns.
        swath = np.sin(np.pi * self.across / SWATH)
        striped = np.clip(swath * 5.0, -1.0, 1.0) * np.select([self.kind == MOWN, self.kind == HAY, self.kind == CORN], [0.11, 0.09, 0.04], 0.0)
        rows = np.where(self.kind == HAY, 0.22 * np.exp(-(swath * 4.0) ** 2), 0.0)
        rim = np.clip((self.edge - 0.4) / 1.6, 0.0, 1.0)
        return 0.74 + (own + striped + rows - 0.74) * rim

    def track(self):
        """How far it's a track, 0 to 1, its middle grown over."""
        worn = np.clip((TRACK + 0.5 - self.off) / 0.8, 0.0, 1.0)
        return worn * (0.55 + 0.45 * np.clip((self.off - 0.35) / 0.4, 0.0, 1.0))

    def lined(self):
        """Whether trees stand along the track nearest by."""
        (i, j), (k, l) = self.block, self.beside
        # The same from either side of it.
        return chance(i + k, j + l, 11) * 0.5 + chance(np.abs(i - k), np.abs(j - l), 12) * 0.5 < 0.5
