# Writes a glTF holding only some of another's root nodes, each moved to
# the origin, its meshes renumbered, beside the original so they share its
# buffers and textures; and sets extras on materials by name. Poly Haven
# ships some models as several side by side (three pines, a hydrant new
# and aged), which this picks apart.
import json
import os


def pick(src, dst, roots, extras=None, recentre=True, materials=None, spots=None):
    """Writes to `dst` the root nodes of glTF `src` named in `roots`,
    recentred unless `recentre` is false or moved to where `spots` ({name:
    (x, y, z)}) has them, with `extras` ({material name: {key: value}})
    set."""
    doc = json.load(open(src))
    nodes = doc["nodes"]
    keep_roots = [i for i in doc["scenes"][doc.get("scene", 0)]["nodes"] if nodes[i].get("name") in roots]
    # Every node under the kept roots, renumbered in order.
    order = []

    def walk(i):
        order.append(i)
        for c in nodes[i].get("children", []):
            walk(c)

    for r in keep_roots:
        walk(r)
    remap = {old: new for new, old in enumerate(order)}
    mesh_map = {}
    out_nodes = []
    for old in order:
        n = dict(nodes[old])
        if old in keep_roots and recentre:
            n.pop("translation", None)
            if spots and n.get("name") in spots:
                n["translation"] = list(spots[n["name"]])
        if "children" in n:
            n["children"] = [remap[c] for c in n["children"]]
        if "mesh" in n:
            mesh_map.setdefault(n["mesh"], len(mesh_map))
            n["mesh"] = mesh_map[n["mesh"]]
        out_nodes.append(n)
    meshes = [None] * len(mesh_map)
    for old, new in mesh_map.items():
        meshes[new] = doc["meshes"][old]
    doc["nodes"] = out_nodes
    doc["meshes"] = meshes
    doc["scenes"] = [{"nodes": [remap[r] for r in keep_roots]}]
    doc["scene"] = 0
    for m in doc.get("materials", []):
        if extras and m.get("name") in extras:
            m.setdefault("extras", {}).update(extras[m["name"]])
        # Fields set on a material by name; a field set to None is taken
        # off.
        for key, value in (materials or {}).get(m.get("name"), {}).items():
            if value is None:
                m.pop(key, None)
            else:
                m[key] = value
    json.dump(doc, open(dst, "w"))
    return dst


if __name__ == "__main__":
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fun-out", "polyhaven")
    pine = os.path.join(base, "pine_tree_01", "pine_tree_01_1k.gltf")
    for k in "abc":
        pick(pine, os.path.join(base, "pine_tree_01", "pine_%s.gltf" % k), ["pine_tree_01_%s_LOD0" % k],
             {"pine_tree_01_twig": {"detail": 6}})
    hydrant = os.path.join(base, "fire_hydrant", "fire_hydrant_1k.gltf")
    pick(hydrant, os.path.join(base, "fire_hydrant", "fire_hydrant_aged.gltf"),
         ["fire_hydrant_aged", "fire_hydrant_cap_01_aged", "fire_hydrant_cap_02_aged", "fire_hydrant_cap_03_aged",
          "fire_hydrant_chain_aged"])
    lamp = os.path.join(base, "street_lamp_01", "street_lamp_01_1k.gltf")
    glow = {"emissiveFactor": [1.0, 0.74, 0.45], "alphaMode": None,
            "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": 6.0}}}
    bulb = dict(glow, extensions={"KHR_materials_emissive_strength": {"emissiveStrength": 40.0}})
    pick(lamp, os.path.join(base, "street_lamp_01", "street_lamp_lit.gltf"), ["street_lamp_01"], recentre=False,
         materials={"street_lamp_01_glass": glow, "street_lamp_01_bulb": bulb})
    print("picked")
