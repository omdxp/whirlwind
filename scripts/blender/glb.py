# Rewrites a glb's materials once Blender has exported it: each material is
# matched by a word in its name to a kind, which sets how alpha cuts it,
# whether both its sides are drawn and the look Whirlwind shades it with.
import json
import struct

# What a kind does: alpha cutoff (None for opaque), both sides, look.
KINDS = {
    "opaque": (None, False, None),
    "two": (None, True, None),
    "mask": (0.5, True, None),
    "hair": (0.5, True, "hair"),
    "skin": (None, False, "skin"),
    "leaf": (0.4, True, "leaf"),
    "broad": (0.4, True, "leaf"),
    "blade": (None, False, "leaf"),
    "window": (None, False, "window"),
}


# What kind of leaf each is, as `LEAF_BROAD` and `LEAF_BLADE` in model.fn
# have it.
LEAVES = {"broad": 1, "blade": 2}


def patch(path, rules, default="opaque", ground=None, crags=None, worn=None, laid=None):
    """Applies `rules`, (word, kind) pairs tried in order against each
    material's lower-cased name, to the glb at `path` in place. `ground`
    names, by material, the one its surface mixes into, making it ground,
    and `laid` the material whose picture's laid over it and how many metres
    either side of the world's middle that reaches;
    `crags` likewise the rock a mountain's surface has the relief of;
    `worn` what's come over a surface, and how it wears, as `Look.Worn` in
    model.fn has it."""
    data = open(path, "rb").read()
    length = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + length])
    rest = data[20 + length:]
    for m in doc.get("materials", []):
        name = m.get("name", "").lower()
        kind = default
        for word, k in rules:
            if word in name:
                kind = k
                break
        cutoff, both, look = KINDS[kind]
        m.pop("alphaMode", None)
        m.pop("alphaCutoff", None)
        m["doubleSided"] = both
        if cutoff is not None:
            m["alphaMode"] = "MASK"
            m["alphaCutoff"] = cutoff
        if look is not None:
            m.setdefault("extras", {})["look"] = look
            if kind in LEAVES:
                m["extras"]["look_params"] = [LEAVES[kind], 0, 0, 0]
        if m.get("name") in (ground or {}):
            m["extras"] = {"look": "ground", "over": ground[m["name"]]}
            if m["name"] in (laid or {}):
                m["extras"]["laid"], m["extras"]["reach"] = laid[m["name"]]
        if m.get("name") in (crags or {}):
            m["extras"] = {"look": "crag", "over": crags[m["name"]]}
        if m.get("name") in (worn or {}):
            over, ways = worn[m["name"]]
            m["extras"] = {"look": "worn", "over": over, "look_params": [0, ways, 0, 0]}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * ((4 - len(text) % 4) % 4)
    total = 12 + 8 + len(text) + len(rest)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(text), 0x4E4F534A) + text + rest
    open(path, "wb").write(out)


def tint(path, tints):
    """Multiplies the base colour of each material of the glb at `path`
    whose lower-cased name holds a word of `tints` by that word's colour,
    in place: one outfit worn in many colours."""
    data = open(path, "rb").read()
    length = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + length])
    rest = data[20 + length:]
    for m in doc.get("materials", []):
        name = m.get("name", "").lower()
        for word, colour in tints.items():
            if word in name:
                m.setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = list(colour)
                break
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * ((4 - len(text) % 4) % 4)
    total = 12 + 8 + len(text) + len(rest)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(text), 0x4E4F534A) + text + rest
    open(path, "wb").write(out)
