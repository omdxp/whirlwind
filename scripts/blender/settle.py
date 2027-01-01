# Seats what the valley's layouts place on what was built. Poly Haven lays
# its scans out as sets, four ferns in a square or seventeen tufts in a
# row, and the heights things are placed at come from the land's shape, not
# the meshes made of it. This takes the sets apart, puts each plant and
# stone on the surface under it, leaning with the slope, and roots what
# grows from the quay's wall in the stone. It rewrites valley.toml and
# town.toml in the folder given, after valley.py, alps.py and town.py have
# run, and changes nothing when run again. Run it as
# `blender -b --python scripts/blender/settle.py -- OUTDIR`.
import json
import math
import numpy as np
import os
import random
import re
import struct
import sys
import zlib
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from gltf_pick import pick

ROOT = os.path.join(common.HERE, "..", "..")
SCANS = "fun-out/polyhaven/%s/%s"
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
UP = Vector((0, 1, 0))

# The tufts low plants' sets are gathered into, each of these of its pieces.
TUFTS = {
    "grass_medium_01": [
        ["large_b", "mid_b", "tall_b", "small_a", "tall_c", "mid_c", "tiny_a", "tiny_e"],
        ["large_a", "large_c", "tall_a", "mid_a", "small_b", "tiny_c", "tiny_d", "tiny_f", "tiny_b"],
    ],
    "grass_medium_02": [["e", "d", "c", "b", "a"]],
    "nettle_plant": [["tall_a", "tall_b", "medium_a", "medium_b", "small_a", "small_b"]],
    "shrub_03": [["a", "b", "c", "d"]],
}
# How far apart a tuft's pieces stand, metres.
TUFT_GAP = {"grass_medium_01": 0.11, "grass_medium_02": 0.13, "nettle_plant": 0.06, "shrub_03": 0.1}
# Sets of things that stand on their own.
APART = ("fern_02", "shrub_02", "rock_moss_set_01", "rock_moss_set_02", "pine_sapling_small")
# How much of the ground's slope each kind leans with, and how deep it sits
# in it, metres at its own size.
LEANS = {"fern_02": (0.8, 0.02), "grass_medium": (0.9, 0.015), "nettle": (0.5, 0.01), "shrub": (0.3, 0.05), "rock_moss": (0.9, 0.1),
         "pine_sapling": (0.1, 0.03), "dead_tree_trunk": (1.0, 0.1), "dry_branches": (1.0, 0.03), "tree_stump": (0.3, 0.05)}
# What grows from the quay's wall, within this far of it.
WALL_PLANTS = ("fern_02", "grass_medium")
WALL_REACH = 0.9
# A tree's foot is this wide, metres from its middle, and all of it in the
# ground.
TREE_FOOT = 0.45
# Something this near to where it belongs stays as it is.
NEAR = 0.02


def surfaces(path, wanted=None):
    """The triangles of the glb at `path`, those of materials with `wanted`
    in their names, as a tree to cast rays at."""
    data = open(path, "rb").read()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + length])
    start = 28 + length

    def read(i, parts):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        kind = np.dtype(TYPES[a["componentType"]])
        stride = v.get("byteStride", 0) or kind.itemsize * parts
        at = start + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.ndarray((a["count"], parts), kind, data, at, (stride, kind.itemsize))
    points, faces, base = [], [], 0
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        q = node.get("rotation", [0, 0, 0, 1])
        place = np.array(Matrix.LocRotScale(Vector(node.get("translation", [0, 0, 0])), Quaternion((q[3], q[0], q[1], q[2])),
                                            Vector(node.get("scale", [1, 1, 1]))), np.float32)
        for part in doc["meshes"][node["mesh"]]["primitives"]:
            name = doc["materials"][part["material"]]["name"] if "material" in part else ""
            if wanted and wanted not in name:
                continue
            p = read(part["attributes"]["POSITION"], 3) @ place[:3, :3].T + place[:3, 3]
            points.append(p)
            faces.append(read(part["indices"], 1).reshape(-1, 3).astype(np.int64) + base)
            base += len(p)
    return BVHTree.FromPolygons(np.concatenate(points).tolist(), np.concatenate(faces).tolist(), all_triangles=True)


def under(grounds, x, y, z):
    """Where a line down from (x, y, z) first meets `grounds`, and which
    way that faces; None where it doesn't."""
    best = None
    for g in grounds:
        at, facing, _, _ = g.ray_cast(Vector((x, y, z)), -UP)
        if at is not None and (best is None or at.y > best[0].y):
            best = (at, facing if facing.y > 0 else -facing)
    return best


def parted(name):
    """Writes what the set `name` is taken apart into beside it, each a model
    of its own standing at its origin; each one's path and where in the set
    it stood."""
    out = []
    src = os.path.join(ROOT, SCANS % (name, name + "_1k.gltf"))
    stood = {n["name"]: n.get("translation", [0, 0, 0]) for n in json.load(open(src))["nodes"] if "mesh" in n}
    if name in TUFTS:
        for k, pieces in enumerate(TUFTS[name]):
            roots = [next(n for n in stood if n in ("%s_%s_LOD0" % (name, p), "%s_%s" % (name, p))) for p in pieces]
            # The largest in the middle and the rest about it, no two in line.
            spots = {r: (TUFT_GAP[name] * math.sqrt(i) * math.cos(i * 2.4), 0.0, TUFT_GAP[name] * math.sqrt(i) * math.sin(i * 2.4))
                     for i, r in enumerate(roots)}
            path = SCANS % (name, "%s_tuft_%s.gltf" % (name, "abc"[k]))
            pick(src, os.path.join(ROOT, path), roots, spots=spots)
            out.append((path, None))
    else:
        for piece, at in stood.items():
            path = SCANS % (name, "%s_alone.gltf" % piece)
            pick(src, os.path.join(ROOT, path), [piece], spots={piece: (0.0, at[1], 0.0)})
            out.append((path, Vector((at[0], 0.0, at[2]))))
    return out


class Prop:
    def __init__(self, model, at, turn, scale):
        self.model, self.at, self.scale = model, Vector(at), scale
        self.turn = Matrix.Rotation(math.radians(turn[2]), 3, "Z") @ Matrix.Rotation(math.radians(turn[1]), 3, "Y") @ Matrix.Rotation(math.radians(turn[0]), 3, "X")

    def set_of(self):
        """The set it's all of, or a piece of."""
        m = re.search(r"polyhaven/([^/]*)/", self.model)
        return m.group(1) if m else os.path.basename(self.model)[:-4]

    def stand(self, at, turn):
        self.at, self.turn = at, turn

    def text(self):
        a = [math.degrees(v) for v in self.turn.to_euler("XYZ")]
        return "\n".join(["[[prop]]", 'model = "%s"' % self.model, "at = [%s, %s, %s]" % tuple(round(v, 3) for v in self.at),
                          "turn = [%s, %s, %s]" % tuple(round(v, 2) + 0.0 for v in a), "scale = %s" % round(self.scale, 3), "solid = false", ""])


def leant(turn, facing, much):
    """`turn` tipped `much` of the way from upright to `facing`."""
    yaw = math.atan2(turn[0][2], turn[2][2])
    tip = UP.rotation_difference(UP.lerp(facing, much).normalized())
    return tip.to_matrix() @ Matrix.Rotation(yaw, 3, "Y")


def taken_apart(p, town, sets):
    """What `p` becomes: itself, or each piece of the set it places. In the
    town, where there's only room for one, one of them."""
    name = p.set_of()
    own = random.Random(zlib.crc32(("%s %.1f %.1f" % (name, p.at.x, p.at.z)).encode()))
    if (name not in TUFTS and name not in APART) or not p.model.endswith("_1k.gltf"):
        return [p]
    if name not in sets:
        sets[name] = parted(name)
    out = []
    for k, (path, stood) in enumerate([own.choice(sets[name])] if town else sets[name]):
        if town:
            at = p.at
        elif stood is None:
            way = own.uniform(0, math.tau)
            at = p.at + Vector((math.cos(way), 0, math.sin(way))) * (k * own.uniform(0.5, 1.1) * p.scale)
        else:
            at = p.at + p.turn @ (stood * p.scale)
        out.append(Prop(path, at, (0, math.degrees(own.uniform(0, math.tau)), 0), p.scale))
    return out


def rooted(p, wall):
    """Roots `p` in the quay's wall, where it's one of what grows from it;
    whether it was."""
    if not p.set_of().startswith(WALL_PLANTS):
        return False
    foot = p.at
    at, facing, _, away = wall.find_nearest(foot, WALL_REACH)
    if at is None or abs(facing.y) > 0.5:
        return False
    if away < NEAR * 2 and p.turn[1][1] < 0.9:
        return True
    own = random.Random(zlib.crc32(("%.1f %.1f" % (at.y, at.z)).encode()))
    if (at - foot).dot(facing) > 0 and away > 0.05:
        facing = -facing
    # Out of the joint and up toward the light, its crown over the roots.
    grows = (facing * own.uniform(0.9, 1.2) + UP * own.uniform(0.5, 0.9) + Vector((0, 0, own.uniform(-0.25, 0.25)))).normalized()
    turn = UP.rotation_difference(grows).to_matrix() @ Matrix.Rotation(own.uniform(0, math.tau), 3, "Y")
    p.stand(at - facing * 0.02, turn)
    return True


def seated(p, grounds, town):
    """Puts `p` on the ground under it; how far that moved it."""
    name = p.set_of()
    foot = p.at
    tree = "/trees/" in p.model
    kind = next((v for k, v in LEANS.items() if name.startswith(k)), None)
    if not tree and kind is None:
        return 0.0
    # What's over it in the town, a roof or an awning, isn't its ground.
    hit = under(grounds, foot.x, foot.y + (0.2 if town else 60.0), foot.z)
    if hit is None:
        return 0.0
    at, facing = hit
    if tree:
        slope = math.hypot(facing.x, facing.z) / max(facing.y, 0.2)
        sink = min(1.5, 0.1 + slope * TREE_FOOT * p.scale)
        turn = p.turn
    else:
        much, sink = kind
        sink *= p.scale
        turn = leant(p.turn, facing, much)
    goal = at - UP * sink
    moved = goal.y - foot.y
    # On the town's paving only what's off it moves.
    if town and -0.12 < moved < NEAR:
        return 0.0
    # As it was left the last time.
    if abs(moved) < NEAR / 4 and (p.turn @ UP).dot(turn @ UP) > 0.9999:
        return 0.0
    p.stand(goal, turn)
    return moved


def main():
    out_dir = sys.argv[sys.argv.index("--") + 1]
    land = [surfaces(os.path.join(out_dir, g + ".glb")) for g in ("land", "mountains", "track")]
    built = [surfaces(os.path.join(out_dir, g + ".glb")) for g in ("town", "quay", "bridge")]
    wall = surfaces(os.path.join(out_dir, "quay.glb"), "quay_stone")
    sets = {}
    block = re.compile(r'\[\[prop\]\]\nmodel = "([^"]*)"\nat = \[([^\]]*)\]\nturn = \[([^\]]*)\]\nscale = ([\d.]+)\nsolid = false\n')
    for name in ("valley.toml", "town.toml"):
        town = name == "town.toml"
        moves = {}

        def settled(m):
            at, turn = ([float(v) for v in m.group(k).split(",")] for k in (2, 3))
            lines = []
            parts = taken_apart(Prop(m.group(1), at, turn, float(m.group(4))), town, sets)
            for p in parts:
                if town and rooted(p, wall):
                    moves.setdefault((p.set_of(), "on the wall"), []).append(0.0)
                else:
                    moves.setdefault((p.set_of(), "on the ground"), []).append(seated(p, land + built if town else land, town))
                lines.append(p.text())
            return "\n".join(lines)
        path = os.path.join(out_dir, name)
        text = block.sub(settled, open(path, encoding="utf8", newline="\n").read())
        open(path, "w", encoding="utf8", newline="\n").write(text)
        for (kind, where), by in sorted(moves.items()):
            far = [abs(v) for v in by if abs(v) > NEAR]
            print("%-11s %-24s %5d %s, %d moved, %.2f m at most" % (name, kind, len(by), where, len(far), max(far, default=0.0)))


main()
