# Makes the people the valley scene's town and ranch are walked by: each a
# MakeHuman body from MPFB with the CC0 MakeHuman system assets' skin,
# clothes and hair, rigged with MPFB's game-engine skeleton, walking and
# standing by 100STYLE motion capture retargeted onto it, its long hair
# hung on chains of joints Whirlwind swings by physics. Each is written as
# a glb into the folder given, its textures halved to keep it small. Run
# it as `blender -b --python scripts/blender/people.py -- OUTDIR [NAME...]`.
#
# Needs the MPFB extension and the MakeHuman system assets installed in
# Blender, and scripts/fetch-assets.sh run for the motion capture.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb
import retarget
from mathutils import Vector
from bl_ext.user_default.mpfb.services.humanservice import HumanService

MOCAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "mocap", "100style")

# Who walks the valley: a file name, then their build and what they wear.
# Age runs 0 to 1, where 0.5 is 25 and 1 is 90.
CAST = [
    ("walker_a", dict(gender=1.0, age=0.5, race="caucasian", skin="young_caucasian_male",
                      hair="short02", clothes=["male_casualsuit01", "shoes01"])),
    ("walker_b", dict(gender=0.0, age=0.5, race="caucasian", skin="young_caucasian_female",
                      hair="ponytail01", clothes=["female_casualsuit01", "shoes02"])),
    ("walker_c", dict(gender=1.0, age=0.7, race="african", skin="middleage_african_male",
                      hair="short04", clothes=["male_casualsuit04", "shoes03"])),
    ("walker_d", dict(gender=0.0, age=0.55, race="african", skin="young_african_female",
                      hair="bob02", clothes=["female_elegantsuit01", "shoes06"])),
    ("walker_e", dict(gender=1.0, age=0.88, race="caucasian", skin="old_caucasian_male",
                      hair="short03", clothes=["male_elegantsuit01", "fedora01", "shoes04"])),
    ("walker_f", dict(gender=0.0, age=0.68, race="asian", skin="middleage_asian_female",
                      hair="long01", clothes=["female_casualsuit02", "shoes02"])),
    ("walker_g", dict(gender=1.0, age=0.48, race="asian", skin="young_asian_male",
                      hair="short01", clothes=["male_casualsuit03", "shoes05"])),
    ("walker_h", dict(gender=0.0, age=0.85, race="african", skin="old_african_female",
                      hair="bob01", clothes=["female_sportsuit01", "shoes01"])),
    ("rancher", dict(gender=1.0, age=0.72, race="caucasian", skin="middleage_caucasian_male",
                     hair="short02", clothes=["male_worksuit01", "fedora_cocked", "shoes05"],
                     muscle=0.7, weight=0.6)),
]

# Which materials alpha cuts, and which are skin, by a word in their name.
RULES = [("eyebrow", "mask"), ("eyelash", "mask"), ("fedora", "two"), ("body", "skin")]
HAIRS = ["short", "long", "bob", "ponytail", "braid", "afro"]

# The hair styles that hang loose enough to swing; short cuts keep to the
# head.
SWINGS = ["ponytail", "long", "braid", "bob"]

# Chains a head of long hair hangs on, and joints along each.
CHAINS = 7
LINKS = 4


def make_person(spec):
    info = HumanService._create_default_human_info_dict()
    ph = info["phenotype"]
    ph["gender"] = spec["gender"]
    ph["age"] = spec["age"]
    ph["muscle"] = spec.get("muscle", 0.5)
    ph["weight"] = spec.get("weight", 0.5)
    ph["race"] = {r: (1.0 if r == spec["race"] else 0.0) for r in ("asian", "caucasian", "african")}
    info["skin_mhmat"] = spec["skin"] + ".mhmat"
    info["skin_material_type"] = "MAKESKIN"
    info["eyes"] = "high-poly.mhclo"
    info["eyebrows"] = ("eyebrow001.mhclo" if spec["gender"] > 0.5 else "eyebrow010.mhclo")
    info["eyelashes"] = "eyelashes01.mhclo"
    info["hair"] = spec["hair"] + ".mhclo"
    info["clothes"] = [c + ".mhclo" for c in spec["clothes"]]
    info["rig"] = "game_engine"
    info["alternative_materials"] = {}
    settings = HumanService.get_default_deserialization_settings()
    settings["subdiv_levels"] = 0
    return HumanService.deserialize_from_dict(info, settings)


def hair_object(hair):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.endswith("." + hair):
            return o
    return None


def add_hair_chains(rig, hair):
    """Hangs the part of `hair` below the head on chains of joints named
    hair_C_K, rooted at the head; hair that stays on the head keeps to it.
    Returns how many chains it hung."""
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    head = rig.data.bones["head"]
    top = rig.matrix_world @ head.tail_local
    base = rig.matrix_world @ head.head_local
    centre = (top + base) * 0.5
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = hair.evaluated_get(deps).to_mesh()
    world = [hair.matrix_world @ v.co for v in mesh.vertices]
    hair.evaluated_get(deps).to_mesh_clear()
    # What hangs: hair below the middle of the head, when there's enough
    # of it reaching far enough down to swing.
    below = centre.z - 0.02
    hanging = [i for i, p in enumerate(world) if p.z < below]
    if len(hanging) < 40:
        rig.data.pose_position = "POSE"
        return 0
    angle = {i: math.atan2(world[i].x - centre.x, -(world[i].y - centre.y)) for i in hanging}
    ordered = sorted(hanging, key=lambda i: angle[i])
    # Chain centres at even shares of the hanging hair, by angle round the
    # head.
    centres = [angle[ordered[int((c + 0.5) * len(ordered) / CHAINS)]] for c in range(CHAINS)]
    members = [[] for _ in range(CHAINS)]
    for i in hanging:
        c = min(range(CHAINS), key=lambda k: abs(angle[i] - centres[k]))
        members[c].append(i)
    bottom = min(world[i].z for i in hanging)
    levels = [below + (bottom - below) * k / LINKS for k in range(LINKS + 1)]
    band = (below - bottom) / LINKS * 0.6
    joints = []
    for c in range(CHAINS):
        pts = []
        for z in levels:
            near = [world[i] for i in members[c] if abs(world[i].z - z) < band] or [world[i] for i in members[c]]
            p = sum(near, Vector()) / len(near)
            pts.append(Vector((p.x, p.y, z)))
        joints.append(pts)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    inv = rig.matrix_world.inverted()
    for c in range(CHAINS):
        parent = rig.data.edit_bones["head"]
        for k in range(LINKS + 1):
            b = rig.data.edit_bones.new("hair_%d_%d" % (c, k))
            b.head = inv @ joints[c][k]
            nxt = joints[c][k + 1] if k < LINKS else joints[c][k] + (joints[c][k] - joints[c][k - 1]) * 0.5
            b.tail = inv @ nxt
            b.parent = parent
            b.use_deform = True
            parent = b
    bpy.ops.object.mode_set(mode="OBJECT")
    # Weights: smooth along each chain, blended between the two chains
    # nearest by angle, fading into the head at the top.
    groups = {}
    for c in range(CHAINS):
        for k in range(LINKS + 1):
            n = "hair_%d_%d" % (c, k)
            groups[n] = hair.vertex_groups.get(n) or hair.vertex_groups.new(name=n)
    head_group = hair.vertex_groups.get("head")
    for i in hanging:
        p = world[i]
        u = (below - p.z) / (below - bottom) * LINKS
        near = sorted(range(CHAINS), key=lambda k: abs(angle[i] - centres[k]))[:2]
        da = abs(angle[i] - centres[near[0]])
        db = abs(angle[i] - centres[near[1]])
        share = [db / (da + db + 1e-6), da / (da + db + 1e-6)]
        weights = {}
        for chain, s in zip(near, share):
            for k in range(LINKS + 1):
                w = max(0.0, 1.0 - abs(u - (k + 0.5)))
                if w > 0:
                    n = "hair_%d_%d" % (chain, k)
                    weights[n] = weights.get(n, 0) + w * s
        on_head = max(0.0, 1.0 - 2.0 * u)
        total = sum(weights.values()) + on_head
        if head_group is not None:
            head_group.add([i], on_head / total, "REPLACE")
        for n, w in weights.items():
            groups[n].add([i], w / total, "REPLACE")
    rig.data.pose_position = "POSE"
    return CHAINS


def shrink_images(limit=1024):
    for img in bpy.data.images:
        if img.size[0] > limit or img.size[1] > limit:
            f = limit / max(img.size[0], img.size[1])
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))


def build(name, spec, out_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_person(spec)
    rig = bpy.data.objects["Human.rig"]
    hair = hair_object(spec["hair"])
    swings = hair is not None and any(spec["hair"].startswith(h) for h in SWINGS)
    chains = add_hair_chains(rig, hair) if swings else 0
    speed = retarget.retarget(rig, os.path.join(MOCAP, "Neutral_FW.bvh"), os.path.join(MOCAP, "Neutral_ID.bvh"))
    shrink_images()
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_apply=True, export_yup=True, export_image_format="AUTO")
    glb.patch(path, RULES + [(h, "hair") for h in HAIRS])
    print("PERSON", name, "walks at %.3f m/s," % speed, chains, "hair chains")


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out_dir = args[0]
    only = args[1:]
    os.makedirs(out_dir, exist_ok=True)
    for name, spec in CAST:
        if not only or name in only:
            build(name, spec, out_dir)


main()
