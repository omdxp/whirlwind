# Where there's room to stand: a map of how far each spot of the ground is
# from the nearest thing in the way of a person walking, worked out from
# what was built, wall by wall and step by step, and the lines people walk
# moved to run where there's room.
import math
import struct
import zlib

import numpy as np

# The map's cells, in metres, how far it measures, and what a person is
# stopped by: anything standing higher than a kerb's worth over the
# paving and lower than their head.
CELL = 0.2
REACH = 2.5
STEP, HEAD = 0.07, 1.9
# What a line keeps off what's in the way, where there's the room, and the
# least a person gets through.
WANT, LEAST = 0.62, 0.28


class Clearing:
    """The ground x0..x1 by y0..y1, all of it clear at first."""

    def __init__(self, bounds):
        self.x0, self.y0 = bounds[0], bounds[2]
        self.nx = int(math.ceil((bounds[1] - bounds[0]) / CELL))
        self.ny = int(math.ceil((bounds[3] - bounds[2]) / CELL))
        self.solid = np.zeros((self.ny, self.nx), bool)
        self.far = None

    def spread(self, field, step=1.0):
        """`field(p)` over the whole map, asked every `step` metres and
        read between."""
        gx = np.arange(0, int(self.nx * CELL / step) + 2)
        gy = np.arange(0, int(self.ny * CELL / step) + 2)
        known = np.array([[field((self.x0 + i * step, self.y0 + j * step)) for i in gx] for j in gy], np.float32)
        u = (np.arange(self.nx) + 0.5) * CELL / step
        v = (np.arange(self.ny) + 0.5) * CELL / step
        i, j = u.astype(int), v.astype(int)
        fu, fv = (u - i)[None, :], (v - j)[:, None]
        top = known[j][:, i] * (1 - fu) + known[j][:, i + 1] * fu
        low = known[j + 1][:, i] * (1 - fu) + known[j + 1][:, i + 1] * fu
        return top * (1 - fv) + low * fv

    def cells(self, x, y):
        i = np.floor((x - self.x0) / CELL).astype(int)
        j = np.floor((y - self.y0) / CELL).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < self.nx) & (j < self.ny)
        return i, j, ok

    def build(self, corners, floor):
        """What the triangles `corners`, (n, 3, 3), block, standing on
        ground whose height over the map is `floor`."""
        low, high = corners[..., 2].min(axis=1), corners[..., 2].max(axis=1)
        middle = corners.mean(axis=1)
        i, j, ok = self.cells(middle[:, 0], middle[:, 1])
        i, j = np.clip(i, 0, self.nx - 1), np.clip(j, 0, self.ny - 1)
        ground = floor[j, i]
        near = (high > ground + STEP - 0.3) & (low < ground + HEAD + 0.3)
        tri = corners[near]
        # Each covered with points no further apart than half a cell.
        longest = np.sqrt(np.max(np.stack([((tri[:, k] - tri[:, (k + 1) % 3]) ** 2).sum(axis=1) for k in range(3)]), axis=0))
        parts = np.ceil(longest / (CELL * 0.5)).astype(int).clip(1, 400)
        for n in np.unique(parts):
            some = tri[parts == n]
            a, b = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
            keep = a + b <= n
            u, v = (a[keep] / n).astype(np.float32), (b[keep] / n).astype(np.float32)
            for at in range(0, len(some), max(1, 2000000 // len(u))):
                t = some[at:at + max(1, 2000000 // len(u))]
                p = (t[:, None, 0] * (1 - u - v)[None, :, None] + t[:, None, 1] * u[None, :, None] + t[:, None, 2] * v[None, :, None]).reshape(-1, 3)
                i, j, ok = self.cells(p[:, 0], p[:, 1])
                i, j, z = i[ok], j[ok], p[ok, 2]
                g = floor[j, i]
                hit = (z > g + STEP) & (z < g + HEAD)
                self.solid[j[hit], i[hit]] = True

    def round(self, at, radius):
        """A round thing `radius` across its middle standing at `at`."""
        n = int(radius / CELL) + 2
        ci, cj = int((at[0] - self.x0) / CELL), int((at[1] - self.y0) / CELL)
        for j in range(max(0, cj - n), min(self.ny, cj + n + 1)):
            for i in range(max(0, ci - n), min(self.nx, ci + n + 1)):
                if math.dist((self.x0 + (i + 0.5) * CELL, self.y0 + (j + 0.5) * CELL), at) < radius:
                    self.solid[j, i] = True

    def slab(self, frame, x0, x1, y0, y1):
        """The rectangle x0..x1, y0..y1 of `frame`, a lot built on."""
        nx, ny = int((x1 - x0) / (CELL * 0.5)) + 2, int((y1 - y0) / (CELL * 0.5)) + 2
        u, v = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        m = np.array(frame)
        i, j, ok = self.cells(m[0, 0] * u + m[0, 1] * v + m[0, 3], m[1, 0] * u + m[1, 1] * v + m[1, 3])
        self.solid[j[ok], i[ok]] = True

    def measure(self):
        """How far every spot is from what's in the way, below 0 within it."""
        def off(there):
            n = int(REACH / CELL) + 1
            far = np.where(there, 0.0, 1e6).astype(np.float32)
            down = far.copy()
            for k in range(1, n + 1):
                for s in (k, -k):
                    moved = np.full_like(far, 1e6)
                    if s > 0:
                        moved[s:] = far[:-s]
                    else:
                        moved[:s] = far[-s:]
                    down = np.minimum(down, np.where(moved < 1, k * k, 1e6))
            out = down.copy()
            for k in range(1, n + 1):
                for s in (k, -k):
                    moved = np.full_like(far, 1e6)
                    if s > 0:
                        moved[:, s:] = down[:, :-s]
                    else:
                        moved[:, :s] = down[:, -s:]
                    out = np.minimum(out, moved + k * k)
            return np.minimum(np.sqrt(out) * CELL, REACH)
        self.far = off(self.solid) - off(~self.solid)
        # The half cell each side of an edge.
        self.far = np.where(self.solid, self.far + CELL / 2, self.far - CELL / 2)

    def at(self, p):
        """How clear each of the points `p`, (n, 2), is, and which way is
        clearer."""
        u = np.clip((p[:, 0] - self.x0) / CELL - 0.5, 0, self.nx - 1.001)
        v = np.clip((p[:, 1] - self.y0) / CELL - 0.5, 0, self.ny - 1.001)
        i, j = u.astype(int), v.astype(int)
        fu, fv = u - i, v - j
        a, b, c, d = self.far[j, i], self.far[j, i + 1], self.far[j + 1, i], self.far[j + 1, i + 1]
        value = (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv
        way = np.stack([(b - a) * (1 - fv) + (d - c) * fv, (c - a) * (1 - fu) + (d - b) * fu], axis=1)
        size = np.linalg.norm(way, axis=1, keepdims=True)
        return value, np.where(size > 1e-5, way / np.maximum(size, 1e-5), 0.0)

    def route(self, line):
        """The closed line `line` moved to where there's room: bent off
        what's in its way, and where it's shut off, led round by the
        shortest way through. None where there's no way."""
        p = np.array(line, float)
        if np.linalg.norm(p[0] - p[-1]) < 0.05:
            p = p[:-1]
        for _ in range(3):
            p = self.bend(p)
            shut = self.at(p)[0] < LEAST
            if not shut.any():
                break
            p = self.round_about(p, shut)
            if p is None:
                return None
        value, _ = self.at(p)
        return None if (value < LEAST - 0.06).any() else [tuple(q) for q in p]

    def bend(self, p, rounds=160):
        for k in range(rounds):
            value, way = self.at(p)
            push = np.clip(WANT - value, 0.0, 0.12)[:, None] * way
            even = (np.roll(p, 1, axis=0) + np.roll(p, -1, axis=0)) / 2 - p
            p = p + push + even * (0.4 if k < rounds - 12 else 0.12)
        return p

    def round_about(self, p, shut):
        """`p` with each run of its points marked `shut` replaced by the
        shortest clear way between the points either side."""
        import heapq
        n = len(p)
        if shut.all():
            return None
        first = int(np.argmin(shut))
        p, shut = np.roll(p, -first, axis=0), np.roll(shut, -first)
        out, k = [], 0
        while k < n:
            if not shut[k]:
                out.append(p[k])
                k += 1
                continue
            e = k
            while e < n and shut[e]:
                e += 1
            a = out[-1]
            b = p[e % n]
            cell = lambda q: (int((q[0] - self.x0) / CELL), int((q[1] - self.y0) / CELL))
            start, goal = cell(a), cell(b)
            heap, best, came = [(0.0, start)], {start: 0.0}, {}
            found = False
            while heap and len(best) < 250000:
                _, c = heapq.heappop(heap)
                if c == goal:
                    found = True
                    break
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    q = (c[0] + dx, c[1] + dy)
                    if not (0 <= q[0] < self.nx and 0 <= q[1] < self.ny):
                        continue
                    room = self.far[q[1], q[0]]
                    if room < LEAST and q != goal:
                        continue
                    cost = best[c] + math.hypot(dx, dy) * (1.0 + 2.5 * max(0.0, WANT - room))
                    if cost < best.get(q, 1e9):
                        best[q] = cost
                        came[q] = c
                        heapq.heappush(heap, (cost + math.dist(q, goal), q))
            if not found:
                return None
            way = [goal]
            while way[-1] != start:
                way.append(came[way[-1]])
            for c in way[::-1][2:-2:3]:
                out.append(np.array([self.x0 + (c[0] + 0.5) * CELL, self.y0 + (c[1] + 0.5) * CELL]))
            k = e
        return np.array(out)

    def corner(self):
        """Where the picture's first pixel starts, in the engine's x and z."""
        return self.x0, -(self.y0 + self.ny * CELL)

    def save(self, path):
        """A grey picture of it as the engine lies, its rows along -y: 128 at the edge of
        what's in the way and 50 a metre either side."""
        grey = np.clip(128 + self.far * 50, 0, 255).astype(np.uint8)
        raw = b"".join(b"\0" + row.tobytes() for row in grey[::-1])

        def part(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", self.nx, self.ny, 8, 0, 0, 0, 0)) +
                               part(b"IDAT", zlib.compress(raw, 9)) + part(b"IEND", b""))


def corners(objects):
    """The triangles of `objects` where they stand, (n, 3, 3)."""
    out = []
    kept = {}
    for o in objects:
        mesh = o.data
        got = kept.get(mesh.name)
        if got is None:
            mesh.calc_loop_triangles()
            v = np.empty(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", v)
            i = np.empty(len(mesh.loop_triangles) * 3, np.int32)
            mesh.loop_triangles.foreach_get("vertices", i)
            got = kept[mesh.name] = v.reshape(-1, 3)[i]
        m = np.array(o.matrix_world, np.float32)
        out.append((got @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3, 3))
    return np.concatenate(out)
