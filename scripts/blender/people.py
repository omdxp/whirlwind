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
import bmesh
import bpy
import math
import numpy as np
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb
import retarget
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bl_ext.user_default.mpfb.services.humanservice import HumanService

MOCAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "mocap", "100style")

# Who walks the valley, each a person of their own: their build and years,
# the skin they're painted with, how their hair's cut, what they wear and
# the colour each piece is dyed, and the features of their face, drawn
# from `face`, their own number. Races are shares, so faces mix as
# families do.
AF, AS, CA = "african", "asian", "caucasian"
PEOPLE = [
    # The market's sellers first.
    dict(face=3, man=True, age=0.66, race={CA: 1}, skin="middleage_caucasian_male", hair="short01", hue=(0.30, 0.27, 0.25),
         build=(0.6, 0.72, 0.5), eyes="blue", beard="wdg_scruffy_beard",
         wears={"toigo_fisherman_sweater": (0.15, 0.21, 0.30), "mindfront_male_trousers_1": None, "toigo_ankle_boots_male": (0.22, 0.14, 0.09)}, cap=("jujube_newsboy_cap", (0.24, 0.22, 0.20))),
    dict(face=11, man=False, age=0.68, race={CA: 0.8, AS: 0.2}, skin="onlytheghosts_middle_aged_eurasian_female", hair="elvs_50s_updo", hue=(0.22, 0.13, 0.08),
         build=(0.45, 0.68, 0.42), eyes="brown",
         wears={"ews_striped_shirt": None, "male_worksuit01": (0.17, 0.24, 0.17), "shoes04": None}),
    dict(face=5, man=True, age=0.5, race={AF: 0.8, CA: 0.2}, skin="young_african_male", hair="short04", hue=(0.04, 0.035, 0.03),
         build=(0.72, 0.5, 0.62), eyes="brown",
         wears={"namuhekam_male_polo_shirt": (0.62, 0.58, 0.50), "punkduck_male_classic_jeans": None, "punkduck_comfortable_sneakers": None}),
    # Everyone else.
    dict(face=7, man=False, age=0.5, race={CA: 1}, skin="darthfurby_caucasian_female", hair="elvs_ashley_may_hair", hue=(0.34, 0.20, 0.10),
         build=(0.45, 0.42, 0.55), eyes="green",
         wears={"mindfront_knitted_sweater_01": (0.72, 0.68, 0.60), "punkduck_female_tight_jeans": None, "toigo_ankle_boots_female": (0.30, 0.19, 0.12)}),
    dict(face=13, man=True, age=0.52, race={CA: 1}, skin="mindfront_aksel_skin", hair="culturalibre_hair_05", hue=(0.24, 0.15, 0.09),
         build=(0.62, 0.45, 0.6), eyes="grey",
         wears={"male_casualsuit05": None, "culturalibre_sneakers": None}),
    dict(face=17, man=False, age=0.51, race={AF: 0.75, CA: 0.25}, skin="young_african_female", hair="punkduck_alpha7_curly", hue=(0.05, 0.035, 0.03),
         build=(0.5, 0.45, 0.52), eyes="brown",
         wears={"toigo_camisole_dress_with_full_skirt": (0.72, 0.32, 0.08), "toigo_ballet_flats": (0.20, 0.14, 0.11)}),
    dict(face=19, man=True, age=0.86, race={CA: 1}, skin="old_caucasian_male", hair="short02", hue=(0.62, 0.61, 0.59),
         build=(0.35, 0.55, 0.42), eyes="blue", glasses="kwnet_at_optical_glasses",
         wears={"mindfront_lusekofta": (0.30, 0.12, 0.10), "toigo_wool_pants": (0.20, 0.18, 0.15), "mindfront_shoes_oxford_male": None}),
    dict(face=23, man=False, age=0.88, race={CA: 1}, skin="old_caucasian_female", hair="toigo_curled_under_bob", hue=(0.70, 0.69, 0.67),
         build=(0.35, 0.62, 0.32), eyes="blue", glasses="kwnet_at_optical_glasses",
         wears={"janexx_old_female_sweater": (0.36, 0.30, 0.44), "elvs_gored_midi_skirt": None, "mindfront_shoes_oxford_female": None}),
    dict(face=107, man=True, age=0.58, race={AS: 1}, skin="young_asian_male", hair="culturalibre_hair_02", hue=(0.05, 0.04, 0.04),
         build=(0.5, 0.42, 0.5), eyes="brown", glasses="frankyaye_glasses_library_male",
         wears={"toigo_male_suit_tie_and_jacket": None, "mindfront_shoes_monk_strap_male": None}),
    dict(face=31, man=False, age=0.54, race={AS: 1}, skin="young_asian_female", hair="o4saken_chinesebob01", hue=(0.045, 0.035, 0.035),
         build=(0.42, 0.4, 0.42), eyes="brown",
         wears={"mindfront_knitted_sweater_02": (0.62, 0.60, 0.55), "mindfront_cardigan_long_open_front": (0.36, 0.24, 0.16), "punkduck_female_tight_jeans": (0.05, 0.05, 0.06),
                "mindfront_shoes_monk_strap_female": None}),
    dict(face=37, man=True, age=0.48, race={CA: 0.6, AF: 0.4}, skin="toigo_light_skin_male_bronze", hair="culturalibre_hair_02", hue=(0.05, 0.04, 0.03),
         build=(0.68, 0.45, 0.58), eyes="brownlight",
         wears={"elvs_hooded_sweat_jacket1": (0.26, 0.30, 0.22), "elvs_jeans_straight_leg": None, "punkduck_tennis_shoes": None}),
    dict(face=41, man=False, age=0.62, race={CA: 0.7, AF: 0.3}, skin="callharvey3d_midtoned_female", hair="culturalibre_hair_01", hue=(0.10, 0.06, 0.04),
         build=(0.42, 0.52, 0.5), eyes="brownlight",
         wears={"punkduck_lace_up_blouse": None, "toigo_long_full_skirt": (0.24, 0.10, 0.13), "elvs_flatshoe_plain1": (0.20, 0.14, 0.11)}),
    dict(face=43, man=True, age=0.7, race={AF: 1}, skin="mindfront_skin_male_african_middleage", hair="afro01", hue=(0.20, 0.19, 0.18),
         build=(0.55, 0.62, 0.55), eyes="brown", beard="grinsegold_beard_sigmund_wip",
         wears={"mindfront_knitted_sweater_02": (0.55, 0.36, 0.10), "mindfront_male_trousers_2": None, "mindfront_shoes_oxford_male": None}),
    dict(face=47, man=False, age=0.5, race={CA: 1}, skin="toigo_light_skin_female_freckles", hair="elvs_double_mh_braid", hue=(0.50, 0.20, 0.08),
         build=(0.5, 0.42, 0.48), eyes="green",
         wears={"mindfront_knitted_sweater_02": (0.16, 0.27, 0.23), "elvs_pencil_skirt": (0.34, 0.27, 0.19), "punkduck_female_knee_boots": None}),
    dict(face=53, man=True, age=0.55, race={CA: 1}, skin="young_caucasian_male", hair="short04", hue=(0.16, 0.10, 0.07),
         build=(0.55, 0.42, 0.66), eyes="deepblue",
         wears={"male_casualsuit01": None, "toigo_ankle_boots_male": (0.17, 0.12, 0.09)}),
    dict(face=59, man=False, age=0.56, race={CA: 1}, skin="skalldyrssuppe_creamy_female", hair="toigo_inverted_bob", hue=(0.62, 0.47, 0.27),
         build=(0.42, 0.45, 0.58), eyes="blue",
         wears={"toigo_female_suit": None, "mindfront_shoes_oxford_female": None}),
    dict(face=61, man=True, age=0.62, race={AS: 0.7, CA: 0.3}, skin="middleage_asian_male", hair="short02", hue=(0.09, 0.08, 0.08),
         build=(0.5, 0.6, 0.46), eyes="brown",
         wears={"elvs_male_shirt_untucked_bd1": (0.42, 0.52, 0.62), "elvs_male_trouser": (0.23, 0.20, 0.16), "mindfront_shoes_oxford_male": None}),
    dict(face=67, man=False, age=0.6, race={AF: 0.4, AS: 0.3, CA: 0.3}, skin="cutoff3d_indian_female_skin", hair="elvs_hazel_hair", hue=(0.04, 0.03, 0.03),
         build=(0.42, 0.52, 0.44), eyes="brown",
         wears={"aethelraed_flapper_dress": None, "toigo_mj_cloth_shoes": (0.20, 0.14, 0.11)}),
    dict(face=71, man=True, age=0.5, race={CA: 0.85, AF: 0.15}, skin="toigo_light_skin_male_ginger", hair="short03", hue=(0.46, 0.20, 0.08),
         build=(0.58, 0.5, 0.56), eyes="green", beard="wdg_scruffy_beard",
         wears={"elvs_crude_t-shirt_male": (0.38, 0.17, 0.15), "punkduck_male_classic_jeans": None, "culturalibre_sneakers": None}),
    dict(face=73, man=False, age=0.72, race={AF: 1}, skin="middleage_african_female", hair="elvs_braided_rows", hue=None,
         build=(0.5, 0.62, 0.48), eyes="brown",
         wears={"toigo_shift_dress": (0.10, 0.25, 0.32), "mindfront_cardigan_long_open_front": (0.62, 0.55, 0.42), "toigo_flats": (0.20, 0.14, 0.11)}),
    dict(face=79, man=True, age=0.78, race={AS: 0.5, CA: 0.5}, skin="onlytheghosts_old_eurasian_male", hair="short01", hue=(0.45, 0.44, 0.43),
         build=(0.4, 0.58, 0.44), eyes="brown",
         wears={"elvs_male_shirt_tie_tucked1": (0.70, 0.70, 0.66), "toigo_wool_pants": None, "mindfront_shoes_monk_strap_male": None}),
    dict(face=83, man=False, age=0.49, race={AS: 0.5, CA: 0.5}, skin="onlytheghosts_young_eurasian_female", hair="elvs_wavy_bob", hue=(0.12, 0.07, 0.05),
         build=(0.48, 0.42, 0.5), eyes="brownlight",
         wears={"elvs_hooded_sweat_jacket1": (0.42, 0.15, 0.17), "elvs_jeans_straight_leg": (0.24, 0.32, 0.44), "punkduck_running_shoes_01": None}),
    dict(face=89, man=True, age=0.6, race={CA: 1}, skin="toigo_light_skin_male_freckles", hair="culturalibre_hair_14", hue=(0.13, 0.09, 0.06),
         build=(0.55, 0.55, 0.52), eyes="brown",
         wears={"toigo_male_double-breasted_suit": None, "mindfront_shoes_oxford_male": None}),
    dict(face=97, man=False, age=0.53, race={CA: 1}, skin="young_caucasian_female", hair="long01", hue=(0.42, 0.29, 0.16),
         build=(0.45, 0.4, 0.55), eyes="bluegreen",
         wears={"female_elegantsuit01": (0.30, 0.36, 0.44), "elvs_flatshoe_buckle_1": None}),
]

# How faces differ: each a feature's two ways, by MakeHuman's names, both
# sides of the face together, and how far people stray either way in it.
FEATURES = [
    ("head-scale-horiz-decr", "head-scale-horiz-incr", 0.45), ("head-scale-vert-decr", "head-scale-vert-incr", 0.4),
    ("head-fat-decr", "head-fat-incr", 0.35), ("forehead-trans-backward", "forehead-trans-forward", 0.4),
    ("forehead-temple-decr", "forehead-temple-incr", 0.4), ("eyebrows-trans-down", "eyebrows-trans-up", 0.45),
    ("eyebrows-angle-down", "eyebrows-angle-up", 0.35),
    ("*-eye-scale-decr", "*-eye-scale-incr", 0.28), ("*-eye-trans-in", "*-eye-trans-out", 0.3), ("*-eye-corner1-down", "*-eye-corner1-up", 0.4),
    ("*-eye-corner2-down", "*-eye-corner2-up", 0.4), ("*-eye-bag-decr", "*-eye-bag-incr", 0.4), ("*-eye-height2-decr", "*-eye-height2-incr", 0.35),
    ("nose-scale-horiz-decr", "nose-scale-horiz-incr", 0.4), ("nose-scale-vert-decr", "nose-scale-vert-incr", 0.4),
    ("nose-scale-depth-decr", "nose-scale-depth-incr", 0.35), ("nose-hump-decr", "nose-hump-incr", 0.45),
    ("nose-point-down", "nose-point-up", 0.45), ("nose-volume-decr", "nose-volume-incr", 0.3), ("nose-greek-decr", "nose-greek-incr", 0.3),
    ("nose-nostrils-width-decr", "nose-nostrils-width-incr", 0.35),
    ("mouth-scale-horiz-decr", "mouth-scale-horiz-incr", 0.4), ("mouth-upperlip-volume-decr", "mouth-upperlip-volume-incr", 0.45),
    ("mouth-lowerlip-volume-decr", "mouth-lowerlip-volume-incr", 0.45), ("mouth-trans-down", "mouth-trans-up", 0.3),
    ("mouth-laugh-lines-out", "mouth-laugh-lines-in", 0.4), ("mouth-angles-down", "mouth-angles-up", 0.25),
    ("chin-width-decr", "chin-width-incr", 0.45), ("chin-height-decr", "chin-height-incr", 0.4), ("chin-prominent-decr", "chin-prominent-incr", 0.45),
    ("chin-bones-decr", "chin-bones-incr", 0.4), ("chin-cleft-decr", "chin-cleft-incr", 0.4),
    ("*-cheek-bones-decr", "*-cheek-bones-incr", 0.45), ("*-cheek-volume-decr", "*-cheek-volume-incr", 0.4),
    ("*-ear-scale-decr", "*-ear-scale-incr", 0.4), ("*-ear-wing-decr", "*-ear-wing-incr", 0.4),
]
# What lies over what else is worn stands off it by this much, in metres.
OVER = {"mindfront_cardigan_long_open_front": 0.014, "mindfront_knitted_sweater_01": 0.006, "mindfront_knitted_sweater_02": 0.006, "janexx_old_female_sweater": 0.006,
        "male_worksuit01": 0.006, "punkduck_lace_up_blouse": 0.006, "namuhekam_male_polo_shirt": 0.004, "elvs_hooded_sweat_jacket1": 0.004,
        # A close cut, so near the scalp that it shows through in patches.
        "short01": 0.005, "short02": 0.005, "short03": 0.005, "short04": 0.005}
# Which way people's faces lean at rest, off no expression at all.
AT_EASE = {"mouth-angles-up": 0.3, "eyebrows-angle-up": 0.22, "eyebrows-trans-up": 0.1}
SHAPES = ["head-oval", "head-round", "head-square", "head-rectangular", "head-diamond", "head-triangular", "head-invertedtriangular"]


def features(who):
    """The features of `who`'s face, as MakeHuman's targets and how much of
    each: one shape of head, and every feature a little one way or the
    other, the two sides of the face not quite alike."""
    rng = random.Random(who["face"])
    out = {rng.choice(SHAPES): rng.uniform(0.3, 0.75)}
    for less, more, spread in FEATURES:
        v = max(-0.8, min(0.8, rng.gauss(AT_EASE.get(more, 0.0), spread * 0.85)))
        name = more if v > 0 else less
        for side in ("l", "r") if "*" in name else ("",):
            out[name.replace("*", side)] = abs(v) * (rng.uniform(0.92, 1.08) if side else 1.0)
    if who["age"] > 0.65:
        out["elvs_jowls_1"] = min(0.8, (who["age"] - 0.6) * 2.0)
        out["head-age-incr"] = (who["age"] - 0.6) * 1.2
    return [{"target": k, "value": v} for k, v in out.items()]


# Which materials alpha cuts, and which are skin, by a word in their name.
# The eyes are cut too: a clear cornea stands before each.
RULES = [("brow", "mask"), ("lash", "mask"), ("high-poly", "mask"), ("glasses", "mask"), ("beard", "hair"), ("fedora", "two"), ("body", "skin")]

# The hair styles that hang loose enough to swing; short cuts keep to the
# head.
SWINGS = ["long01", "culturalibre_hair_01", "elvs_ashley_may_hair", "punkduck_alpha7_curly", "elvs_double_mh_braid", "o4saken_chinesebob01",
          "elvs_wavy_bob", "toigo_inverted_bob"]

# Chains a head of long hair hangs on, and joints along each.
CHAINS = 7
LINKS = 4


def make_person(who):
    info = HumanService._create_default_human_info_dict()
    ph = info["phenotype"]
    muscle, weight, height = who["build"]
    ph.update(gender=1.0 if who["man"] else 0.0, age=who["age"], muscle=muscle, weight=weight, height=height, proportions=0.62)
    ph["race"] = {r: who["race"].get(r, 0.0) for r in (AS, CA, AF)}
    info["targets"] = features(who)
    info["skin_mhmat"] = who["skin"] + ".mhmat"
    info["skin_material_type"] = "MAKESKIN"
    info["eyes"] = "high-poly.mhclo"
    info["eyebrows"] = "eyebrow%03d.mhclo" % ([1, 2, 5, 7][who["face"] % 4] if who["man"] else [10, 9, 12, 8][who["face"] % 4])
    info["eyelashes"] = "eyelashes0%d.mhclo" % (1 if who["man"] else 1 + who["face"] % 4)
    info["hair"] = who["hair"] + ".mhclo"
    worn = list(who["wears"]) + [who[k] for k in ("beard", "glasses") if k in who] + ([who["cap"][0]] if "cap" in who else [])
    info["clothes"] = [c + ".mhclo" for c in worn]
    info["rig"] = "game_engine"
    info["alternative_materials"] = {}
    settings = HumanService.get_default_deserialization_settings()
    settings["subdiv_levels"] = 0
    body = HumanService.deserialize_from_dict(info, settings)
    there = {o.name.split(".", 1)[-1] for o in bpy.data.objects}
    lacking = [c for c in worn + [who["hair"]] if c not in there]
    if lacking:
        raise SystemExit("people: %s not found; run scripts/fetch-makehuman.sh" % ", ".join(lacking))
    dress(who)
    return body


def base_image(o):
    """The image `o` is coloured by, and the node that reads it."""
    for m in o.data.materials:
        if m is None or not m.use_nodes:
            continue
        for link in m.node_tree.links:
            if link.to_socket.name == "Base Color":
                seen, node = 0, link.from_node
                while node is not None and node.type != "TEX_IMAGE" and seen < 6:
                    ins = [i for i in node.inputs if i.is_linked and i.type == "RGBA"]
                    node = ins[0].links[0].from_node if ins else None
                    seen += 1
                if node is not None and node.image is not None:
                    return node.image, node
    return None, None


def dye(image, colour):
    """Dyes `image` to `colour`, as a picture holds it: its weave and folds, how light it
    is from place to place, kept and its own colour gone, so black cloth
    dyes as well as white."""
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    light = px[:, :3] @ np.array([0.3, 0.6, 0.1], np.float32)
    seen = px[:, 3] > 0.5
    middle = float(np.median(light[seen])) if seen.any() else 0.5
    # Dark cloth's folds are a small share of nothing much; brought up.
    share = np.clip((light + 0.02) / (middle + 0.02), 0.25, 2.2) ** (0.85 if middle > 0.15 else 0.6)
    px[:, :3] = np.clip(np.array(colour, np.float32)[None, :] * share[:, None], 0.0, 0.97)
    image.pixels.foreach_set(px.ravel())
    image.update()
    image.pack()


def pores(image, name):
    """A map of the skin's fine relief drawn out of its own painting:
    pores and creases are darker than the skin round them."""
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    light = px.reshape(h, w, 4)[..., :3].mean(axis=2)

    def soft(a, r):
        for axis in (0, 1):
            total = np.cumsum(np.concatenate([np.take(a, range(-r, 0), axis), a, np.take(a, range(0, r + 1), axis)], axis), axis)
            n = a.shape[axis]
            a = (np.take(total, range(2 * r, 2 * r + n), axis) - np.take(total, range(0, n), axis)) / (2 * r)
        return a
    fine = soft(light, 1) - soft(soft(light, 6), 6)
    fine = np.clip(fine, -0.05, 0.05) * (h / 2048.0)
    dy, dx = np.gradient(fine)
    n = np.stack([-dx * 22.0, -dy * 22.0, np.ones_like(dx)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    out = bpy.data.images.new(name, w, h, alpha=False)
    out.colorspace_settings.name = "Non-Color"
    flat = np.ones((h, w, 4), np.float32)
    flat[..., :3] = n * 0.5 + 0.5
    out.pixels.foreach_set(flat.ravel())
    out.update()
    out.pack()
    return out


def slim(o):
    """Takes what's worn down to as many vertices as show: some shoes come
    with forty thousand."""
    many = len(o.data.vertices)
    keep = 2600 if any(k in o.name.lower() for k in ("flat", "shoe", "boot", "sneaker")) else 12000
    if many <= keep * 1.2 or o.data.shape_keys is not None:
        return
    fewer = o.modifiers.new("fewer", "DECIMATE")
    fewer.ratio = keep / many
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_move_to_index(modifier=fewer.name, index=0)
        bpy.ops.object.modifier_apply(modifier=fewer.name)
    print("SLIM", o.name, many, "to", len(o.data.vertices))


def matte(o):
    """Takes the shine off a suit whose own map makes it satin."""
    for m in [m for m in o.data.materials if m is not None]:
        for shader in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
            for link in list(shader.inputs["Roughness"].links):
                m.node_tree.links.remove(link)
            shader.inputs["Roughness"].default_value = 0.7


def dress(who):
    """Dyes what `who` wears and their hair, gives them eyes of their own
    colour, and their skin its pores."""
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        part = o.name.split(".")[-1]
        if part != "body":
            slim(o)
        if part in OVER:
            away = o.modifiers.new("over", "DISPLACE")
            away.strength, away.mid_level = OVER[part], 0.0
            o.modifiers.move(len(o.modifiers) - 1, 0)
        image, node = base_image(o)
        if image is None:
            if "cap" in who and part == who["cap"][0]:
                # Its own material isn't found by the name it gives.
                cloth = bpy.data.materials.new(part)
                cloth.use_nodes = True
                shader = cloth.node_tree.nodes["Principled BSDF"]
                shader.inputs["Base Color"].default_value = tuple(c ** 2.2 for c in who["cap"][1]) + (1.0,)
                shader.inputs["Roughness"].default_value = 0.95
                o.data.materials.clear()
                o.data.materials.append(cloth)
            continue
        if o.name.endswith(".body") or part == "body":
            shrink(image, 2048)
            m = [m for m in o.data.materials if m is not None][0]
            tree = m.node_tree
            shader = [n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"]
            if shader:
                relief = tree.nodes.new("ShaderNodeTexImage")
                relief.image = pores(image, "skin_relief")
                turn = tree.nodes.new("ShaderNodeNormalMap")
                turn.inputs["Strength"].default_value = 1.0
                tree.links.new(relief.outputs["Color"], turn.inputs["Color"])
                tree.links.new(turn.outputs["Normal"], shader[0].inputs["Normal"])
            continue
        if "high-poly" in o.name:
            path = os.path.join(os.path.dirname(os.path.dirname(bpy.path.abspath(image.filepath))), "materials", who["eyes"] + "_eye.png")
            if os.path.exists(path):
                node.image = bpy.data.images.load(path)
            continue
        if "suit" in part:
            matte(o)
        colour = who["wears"].get(part)
        if "cap" in who and part == who["cap"][0]:
            colour = who["cap"][1]
        if part == who["hair"] or part == who.get("beard") or "brow" in part:
            colour = who["hue"]
        if colour is not None:
            shrink(image, 1024)
            dye(image, colour)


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


def bake(o):
    """Makes `o`'s mesh what its modifiers make of it at rest, all but the
    skeleton's, which stays."""
    bends = [m for m in o.modifiers if m.type == "ARMATURE"]
    for m in bends:
        m.show_viewport = False
    bpy.context.view_layer.update()
    seen = bpy.context.evaluated_depsgraph_get()
    made = bpy.data.meshes.new_from_object(o.evaluated_get(seen), preserve_all_data_layers=True, depsgraph=seen)
    o.data = made
    for m in [m for m in o.modifiers if m.type != "ARMATURE"]:
        o.modifiers.remove(m)
    for m in bends:
        m.show_viewport = True


def covered(under, tree):
    """How far each vertex of `under` is from being under the surface
    `tree`: None where it isn't, 0 where it's well under, and by how much
    it stands out of it where it pokes through."""
    out = []
    for p, n in under:
        if tree.ray_cast(p, n, 0.045)[0] is not None:
            near = tree.ray_cast(p, n, 0.004)[0] is not None
            out.append(0.003 if near else 0.0)
            continue
        hit = tree.ray_cast(p, -n, 0.016)
        out.append(hit[3] + 0.004 if hit[0] is not None and hit[1].dot(n) > 0.4 else None)
    return out


def layer():
    """Leaves nothing showing through what's worn over it: of each two
    layers, the one mostly over the other is found, what it covers of the
    other is taken away, and what's left near its edge is tucked in."""
    worn = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Ico") and
            not any(k in o.name.lower() for k in ("hair", "brow", "lash", "beard", "glasses", "high-poly", "cap", "braid", "rows", "teeth", "tongue"))
            and any(m.type == "ARMATURE" for m in o.modifiers)]
    worn = [o for o in worn if o.name.split(".")[-1] not in [w["hair"] for w in PEOPLE]]
    for o in worn:
        bake(o)
    for i, a in enumerate(worn):
        for b in worn[i + 1:]:
            at = {}
            for o in (a, b):
                turn = o.matrix_world.to_3x3()
                at[o.name] = [(o.matrix_world @ v.co, (turn @ v.normal).normalized()) for v in o.data.vertices]
            tree = {o.name: BVHTree.FromPolygons([p for p, _ in at[o.name]], [f.vertices for f in o.data.polygons]) for o in (a, b)}
            of_a, of_b = covered(at[a.name], tree[b.name]), covered(at[b.name], tree[a.name])
            many = [sum(1 for c in of if c == 0.0) for of in (of_a, of_b)]
            if max(many) < 8:
                continue
            under, over, how = (a, b, of_a) if many[0] > many[1] else (b, a, of_b)
            mesh = under.data
            hidden = [c is not None for c in how]
            # Whatever's within a ring of showing stays.
            keep = [not h for h in hidden]
            for e in mesh.edges:
                if not hidden[e.vertices[0]] or not hidden[e.vertices[1]]:
                    keep[e.vertices[0]] = keep[e.vertices[1]] = True
            inside = under.matrix_world.inverted().to_3x3()
            for k, c in enumerate(how):
                if c:
                    mesh.vertices[k].co -= inside @ (at[under.name][k][1] * c)
            grid = bmesh.new()
            grid.from_mesh(mesh)
            grid.verts.ensure_lookup_table()
            gone = [f for f in grid.faces if not any(keep[v.index] for v in f.verts)]
            bmesh.ops.delete(grid, geom=gone, context="FACES")
            grid.to_mesh(mesh)
            grid.free()
            mesh.update()
            print("LAYER", over.name, "over", under.name, "covers", sum(hidden), "faces gone", len(gone))


def under_cap(who):
    """Takes away the hair the cap covers, which would poke through it."""
    cap, hair = (next((o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("." + part)), None) for part in (who["cap"][0], who["hair"]))
    if cap is None or hair is None:
        return
    at = [cap.matrix_world @ v.co for v in cap.data.vertices]
    tree = BVHTree.FromPolygons(at, [f.vertices for f in cap.data.polygons])
    low = min(p.z for p in at)
    centre = Vector((sum(p.x for p in at) / len(at), sum(p.y for p in at) / len(at), low))
    grid = bmesh.new()
    grid.from_mesh(hair.data)
    hidden = set()
    for v in grid.verts:
        p = hair.matrix_world @ v.co
        if tree.ray_cast(centre, (p - centre).normalized())[0] is not None and p.z > low:
            hidden.add(v.index)
    gone = [f for f in grid.faces if all(v.index in hidden for v in f.verts)]
    # What's half under it is tucked in, so none of its edge is bare.
    inside = hair.matrix_world.inverted()
    for v in grid.verts:
        if v.index in hidden:
            p = hair.matrix_world @ v.co
            way = (p - centre).normalized()
            room = tree.ray_cast(centre, way)[3] - 0.006
            if (p - centre).length > room:
                v.co = inside @ (centre + way * room)
    bmesh.ops.delete(grid, geom=gone, context="FACES")
    grid.to_mesh(hair.data)
    grid.free()
    hair.data.update()
    print("CAP covers", len(hidden), "of", len(hair.data.vertices), "faces gone", len(gone))


def shrink(image, limit):
    w, h = image.size
    if max(w, h) > limit:
        f = limit / max(w, h)
        image.scale(max(1, int(w * f)), max(1, int(h * f)))


def shrink_images(skin=2048, limit=1024):
    """Keeps what's worn small, the skin fine enough for a face close by."""
    for image in bpy.data.images:
        shrink(image, skin if "skin" in image.name.lower() or "diffuse" in image.name.lower() else limit)


def build(name, who, out_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_person(who)
    if "cap" in who:
        under_cap(who)
    rig = bpy.data.objects["Human.rig"]
    hair = next((o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("." + who["hair"])), None)
    chains = add_hair_chains(rig, hair) if hair is not None and who["hair"] in SWINGS else 0
    speed = retarget.retarget(rig, os.path.join(MOCAP, "Neutral_FW.bvh"), os.path.join(MOCAP, "Neutral_ID.bvh"))
    layer()
    shrink_images()
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_apply=True, export_yup=True, export_image_format="AUTO")
    glb.patch(path, RULES + [(who["hair"].lower(), "hair"), ("hair", "hair")])
    print("PERSON", name, "walks at %.3f m/s," % speed, chains, "hair chains", os.path.getsize(path) >> 20, "MB")


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out_dir = args[0]
    only = args[1:]
    os.makedirs(out_dir, exist_ok=True)
    lines = ["# The people scripts/blender/people.py made for `ww valley`.", ""]
    for k, who in enumerate(PEOPLE):
        name = "person_%02d" % k
        if not only or name in only:
            build(name, who, out_dir)
        lines += ["[[person]]", 'name = "%s"' % name, ""]
    open(os.path.join(out_dir, "people.toml"), "w", newline="\n").write("\n".join(lines))


main()
