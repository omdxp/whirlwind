# What the valley's Blender scripts share: ambientCG's CC0 surfaces
# downloaded into a cache, materials made from them, meshes built from
# lists of points, and glb export with the materials put right.
import bpy
import bmesh
import io
import math
import os
import urllib.request
import zipfile

import glb

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "..", "fun-out", "blender-cache")


def ambientcg(asset, res="1K", fmt="JPG"):
    """The folder holding ambientCG surface `asset`'s maps, downloaded and
    unpacked the first time it's asked for."""
    folder = os.path.join(CACHE, asset)
    if os.path.isdir(folder) and os.listdir(folder):
        return folder
    os.makedirs(folder, exist_ok=True)
    url = "https://ambientcg.com/get?file=%s_%s-%s.zip" % (asset, res, fmt)
    req = urllib.request.Request(url, headers={"User-Agent": "whirlwind-assets"})
    data = urllib.request.urlopen(req, timeout=60).read()
    zipfile.ZipFile(io.BytesIO(data)).extractall(folder)
    return folder


def surface_file(asset, kind, res="1K", fmt="JPG"):
    folder = ambientcg(asset, res, fmt)
    ext = "jpg" if fmt == "JPG" else "png"
    path = os.path.join(folder, "%s_%s-%s_%s.%s" % (asset, res, fmt, kind, ext))
    return path if os.path.exists(path) else None


def load_image(path, colour=True):
    img = bpy.data.images.load(path, check_existing=True)
    if not colour:
        img.colorspace_settings.name = "Non-Color"
    return img


def with_alpha(colour_path, opacity_path, name, spread=False, wanted=None):
    """A new image of `colour_path`'s colour with `opacity_path` as its
    alpha, packed so it travels in the glb; `spread` stretches it over the
    whole of 0 to 1, as heights are wanted, and `wanted` is the linear
    colour the whole's brought to have on the average."""
    import numpy as np
    c = load_image(colour_path)
    o = load_image(opacity_path, colour=False)
    w, h = c.size
    px = np.empty(w * h * 4, dtype=np.float32)
    c.pixels.foreach_get(px)
    op = np.empty(o.size[0] * o.size[1] * 4, dtype=np.float32)
    o.pixels.foreach_get(op)
    px = px.reshape(-1, 4)
    px[:, 3] = op.reshape(-1, 4)[:, 0]
    if spread:
        lo, hi = np.percentile(px[:, 3], (1, 99))
        px[:, 3] = np.clip((px[:, 3] - lo) / max(hi - lo, 1e-4), 0.0, 1.0)
    if wanted is not None:
        c = px[:, :3]
        light = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        light = np.clip(light * (np.array(wanted) / light.mean(axis=0)), 0.0, 1.0)
        px[:, :3] = np.where(light <= 0.0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - 0.055)
    out = bpy.data.images.new(name, w, h, alpha=True)
    out.pixels.foreach_set(px.ravel())
    out.file_format = "PNG"
    out.pack()
    return out


def material(name, colour=None, normal=None, rough=None, base=(1, 1, 1, 1), roughness=0.8,
             metallic=0.0, scale=(1.0, 1.0), alpha=False):
    """A Principled material reading the images given, its texture
    coordinates scaled by `scale`; `base` tints the colour image, or is
    the colour where there's none."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = base
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    uv = None
    if scale != (1.0, 1.0):
        coord = nt.nodes.new("ShaderNodeTexCoord")
        uv = nt.nodes.new("ShaderNodeMapping")
        uv.inputs["Scale"].default_value = (scale[0], scale[1], 1)
        nt.links.new(coord.outputs["UV"], uv.inputs["Vector"])

    def tex(img):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        if uv is not None:
            nt.links.new(uv.outputs["Vector"], t.inputs["Vector"])
        return t

    if colour is not None:
        t = tex(colour if isinstance(colour, bpy.types.Image) else load_image(colour))
        if tuple(base) != (1, 1, 1, 1):
            # Multiplied by the tint, which glTF keeps as the colour factor.
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(t.outputs["Color"], mix.inputs["A"])
            mix.inputs["B"].default_value = base
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha:
            nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    if rough is not None:
        t = tex(load_image(rough, colour=False))
        nt.links.new(t.outputs["Color"], bsdf.inputs["Roughness"])
    if normal is not None:
        t = tex(normal if isinstance(normal, bpy.types.Image) else load_image(normal, colour=False))
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def surface_material(name, asset, scale=(1.0, 1.0), base=(1, 1, 1, 1), roughness=1.0, metallic=0.0, matte=False):
    """A material of ambientCG surface `asset`. A `matte` one leaves its
    roughness map out for `roughness` alone, as ground whose map reads
    glossier than grass or soil seen from a few metres should."""
    return material(name, colour=surface_file(asset, "Color"), normal=surface_file(asset, "NormalGL"),
                    rough=None if matte else surface_file(asset, "Roughness"), base=base, roughness=roughness,
                    metallic=metallic, scale=scale)


def scanned(name, kind, res="1k"):
    """The path of map `kind` of Poly Haven's CC0 surface `name`, downloaded
    the first time it's asked for."""
    path = os.path.join(CACHE, "polyhaven", "%s_%s_%s.jpg" % (name, kind, res))
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/%s/%s/%s_%s_%s.jpg" % (res, name, name, kind, res)
        req = urllib.request.Request(url, headers={"User-Agent": "whirlwind-assets"})
        data = urllib.request.urlopen(req, timeout=60).read()
        open(path, "wb").write(data)
    return path


def ground_material(name, asset, base=(1, 1, 1, 1), roughness=0.9, wanted=None):
    """A ground surface of ambientCG surface `asset`, or Poly Haven's where
    its name is in small letters, its height in its colour's alpha for what
    lies beside it to mix with, brought to the colour `wanted` if given."""
    if asset.islower():
        maps = [scanned(asset, kind) for kind in ("diff", "disp", "nor_gl")]
    else:
        maps = [surface_file(asset, kind) for kind in ("Color", "Displacement", "NormalGL")]
    colour = with_alpha(maps[0], maps[1], name + "_height", spread=True, wanted=wanted)
    return material(name, colour=colour, normal=maps[2], base=base, roughness=roughness, alpha=True)


# How what's built wears, added up, as `Look.Worn` in model.fn has it.
RISES, PATTERNED, LAID, JOINTS = 1, 2, 4, 8
# Each worn material's name, the material come over it and how it wears.
WORN = {}


def worn_material(name, asset, over, ways, wanted=None, roughness=0.9):
    """A surface of `asset` that's stood in the weather, brought to the colour
    `wanted`, material `over` come over it."""
    m = ground_material(name, asset, roughness=roughness, wanted=wanted)
    WORN[m.name] = (over, ways)
    return m


def ground_uv(second, dry):
    """The texture coordinates ground mixing `second` of its other surface
    in, lying `dry`, is given: the file's v runs down, Blender's up."""
    return second, 1.0 - dry


class MeshBuilder:
    """Vertices, texture coordinates and faces gathered by material, made
    into one mesh object at the end."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.uvs = []
        self.mats = []
        self.materials = []

    def slot(self, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        return self.materials.index(mat)

    def add(self, points):
        self.verts.extend(points)
        return len(self.verts) - len(points)

    def face(self, idx, uvs, mat):
        self.faces.append(idx)
        self.uvs.append(uvs)
        self.mats.append(self.slot(mat))

    def build(self, name, smooth=True):
        """The mesh object `name`; `smooth` says whether its faces are shaded
        round, or takes a material's name and says so for that one."""
        # A speck, deep in the ground, of each material that's come over
        # another carries it into the file.
        for m in list(self.materials):
            over = WORN.get(m.name, (None,))[0]
            if over is not None and over not in self.materials:
                x, y, z = self.verts[0]
                i = self.add([(x, y, z - 1.0), (x + 0.01, y, z - 1.0), (x, y + 0.01, z - 1.0)])
                self.face([i, i + 1, i + 2], [(0, 0)] * 3, over)
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        layer = me.uv_layers.new(name="UVMap")
        i = 0
        for poly, uvs in zip(me.polygons, self.uvs):
            for li, uv in zip(poly.loop_indices, uvs):
                layer.data[li].uv = uv
            i += 1
        for m in self.materials:
            me.materials.append(m)
        for poly, mi in zip(me.polygons, self.mats):
            poly.material_index = mi
            poly.use_smooth = smooth(self.materials[mi].name) if callable(smooth) else smooth
        me.validate()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def box(b, lo, hi, mat, scale=1.0):
    """An axis-aligned box from `lo` to `hi` into builder `b`, its faces'
    texture coordinates in metres times `scale`, so tiled surfaces keep
    their size whatever the box's."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    s = b.add(p)
    dx, dy, dz = (x1 - x0) * scale, (y1 - y0) * scale, (z1 - z0) * scale
    ux, uy = x0 * scale, y0 * scale
    faces = [
        ((0, 3, 2, 1), [(ux, uy), (ux, uy + dy), (ux + dx, uy + dy), (ux + dx, uy)]),
        ((4, 5, 6, 7), [(ux, uy), (ux + dx, uy), (ux + dx, uy + dy), (ux, uy + dy)]),
        ((0, 1, 5, 4), [(ux, z0 * scale), (ux + dx, z0 * scale), (ux + dx, z0 * scale + dz), (ux, z0 * scale + dz)]),
        ((2, 3, 7, 6), [(ux + dx, z0 * scale), (ux, z0 * scale), (ux, z0 * scale + dz), (ux + dx, z0 * scale + dz)]),
        ((3, 0, 4, 7), [(uy + dy, z0 * scale), (uy, z0 * scale), (uy, z0 * scale + dz), (uy + dy, z0 * scale + dz)]),
        ((1, 2, 6, 5), [(uy, z0 * scale), (uy + dy, z0 * scale), (uy + dy, z0 * scale + dz), (uy, z0 * scale + dz)]),
    ]
    for f, uv in faces:
        b.face([s + i for i in f], uv, mat)


def shrink_images(limit=1024):
    for img in bpy.data.images:
        if img.size[0] > limit or img.size[1] > limit:
            f = limit / max(img.size[0], img.size[1])
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))


def export(path, rules, objects=None, ground=None, crags=None, laid=None):
    """Writes the scene's meshes, or `objects`, to the glb at `path`, its
    materials then put right by `rules` and `ground` as `glb.patch` reads
    them."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in (objects or [o for o in bpy.context.scene.objects if o.type == "MESH"]):
        o.select_set(True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_image_format="AUTO",
                              export_animations=False)
    glb.patch(path, rules, ground=ground, crags=crags, laid=laid, worn={k: (over.name, ways) for k, (over, ways) in WORN.items()})


def reset():
    WORN.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)


def obox(b, centre, size, mat, rot=None, scale=1.0):
    """A box of `size` round `centre`, turned by matrix `rot`, its faces'
    texture coordinates in its own metres times `scale`."""
    from mathutils import Matrix, Vector
    rot = rot or Matrix.Identity(3)
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    corners = [Vector((sx * hx, sy * hy, sz * hz)) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    c = Vector(centre)
    s = b.add([tuple(c + rot @ p) for p in corners])
    # Corner order: x fastest, then y, then z.
    def uv(face, a, bb):
        return [(p[a] * scale, p[bb] * scale) for p in face]
    quads = [
        ((0, 2, 3, 1), 0, 1), ((4, 5, 7, 6), 0, 1),
        ((0, 1, 5, 4), 0, 2), ((2, 6, 7, 3), 0, 2),
        ((0, 4, 6, 2), 1, 2), ((1, 3, 7, 5), 1, 2),
    ]
    for idx, a, bb in quads:
        pts = [corners[i] + Vector((hx, hy, hz)) for i in idx]
        b.face([s + i for i in idx], uv(pts, a, bb), mat)


def cylinder(b, base, height, radius, mat, sides=12, top_radius=None, caps=True, axis=None):
    """A cylinder up `axis` (z by default) from `base`, narrowing to
    `top_radius`, its sides' texture coordinates in metres."""
    from mathutils import Vector
    axis = Vector(axis or (0, 0, 1)).normalized()
    side = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = axis.cross(side)
    tr = radius if top_radius is None else top_radius
    base = Vector(base)
    ring0 = []
    ring1 = []
    for i in range(sides + 1):
        a = i / sides * math.tau
        d = side * math.cos(a) + other * math.sin(a)
        ring0.append(tuple(base + d * radius))
        ring1.append(tuple(base + axis * height + d * tr))
    s0 = b.add(ring0)
    s1 = b.add(ring1)
    girth = radius * math.tau
    for i in range(sides):
        u0 = i / sides * girth
        u1 = (i + 1) / sides * girth
        b.face([s0 + i, s0 + i + 1, s1 + i + 1, s1 + i], [(u0, 0), (u1, 0), (u1, height), (u0, height)], mat)
    if caps:
        top = b.add([tuple(base + axis * height)])
        bot = b.add([tuple(base)])
        for i in range(sides):
            b.face([top, s1 + i, s1 + i + 1], [(0.5, 0.5), (0, 0), (1, 0)], mat)
            b.face([bot, s0 + i + 1, s0 + i], [(0.5, 0.5), (1, 0), (0, 0)], mat)
