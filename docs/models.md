# Models and scans

## Models

`gltf` loads glTF 2.0 and glb files, their buffers beside them or inline
as base64, their images PNG or JPEG, into a `Model`:

- meshes, eight floats a vertex: position, normal, texture coordinates;
- the images its materials read, and its materials, metallic-roughness
  with glTF's sheen and texture transform extensions;
- the parts that place a mesh in the model with a material;
- for a skinned model, its skeleton and animation clips, and for a shaped
  one, the shapes its meshes blend toward and their names.

A scene's props, a game's player and `ww world -model` take a glTF or glb
model, or its cooked form.

## Cooking

```sh
ww cook assets/models/lantern/Lantern.gltf fun-out/lantern.wwm
```

A cooked model (`.wwm`) loads with no parsing: its meshes, images,
materials, parts, skeleton, clips and shapes laid out as they're read. In
a game's directory, `ww cook` with no arguments cooks every model under
`assets/` that changed into `cooked/`, under the same path, and `ww run`
and `ww package` do it first. Wherever a model is named by its source
path, its cooked form under `cooked/` is used when there is one, and a
model cooked by an older build is cooked again.

## Virtual geometry

A model of 65,536 triangles or more, neither skinned nor shaped, whose
materials are plainly metallic-roughness with no emission texture, is
cut into virtual geometry as it's cooked: a virtual mesh for each
material, its meshes placed as the model places them.

- Each virtual mesh is cut into clusters of up to 124 triangles, each with
  its bounds and the way its triangles face, so a cluster facing away is
  skipped whole.
- Groups of clusters are simplified to half, keeping their borders in
  place so nothing cracks, level after level down to one root; any
  distance picks a cut through the levels with no gaps.
- The clusters are kept in pages, each holding its own vertices, so a
  page loads anywhere on its own. A cooked model holds its pages after
  everything else, and only the clusters' bounds are read as it loads;
  each page is read from the file when the GPU asks for it, and dropped,
  least recently used first, to stay within the budget. Coarser clusters
  stand in until finer ones arrive.

Each frame, the GPU picks every copy's clusters at the detail its
distance needs, leaves out what's hidden behind nearer things, and draws
them all in one go. Their materials' base colour, metal-roughness and
normal textures are a layer each of texture arrays every virtual mesh
shares, so their textures are read on every path the GPU takes, and rays
read the same images.

A model loaded from its source rather than cooked is cut when a scene
loads it, which takes a few seconds for a scan; cook it to skip that.

## Scans

`assets/models/coast-rocks` holds Coast Rocks 05, a photogrammetry scan of
a coastal boulder by Rob Tuytel from Poly Haven, CC0: 771,724 triangles
with 2K textures. `scripts/fetch-assets.sh` downloads its buffer and
textures. It cooks in under three seconds:

```sh
ww cook assets/models/coast-rocks/coast_rocks_05.gltf cooked/models/coast-rocks/coast_rocks_05.wwm
```

`ww world -scan assets/models/coast-rocks/coast_rocks_05.gltf` stands it
before the lantern, and the city scene has it in its park as a prop. A
scan from elsewhere goes in the same way: export it as glTF or glb with
its textures, put it under `assets/`, and name it in a prop.

## Meshes in code

`mesh` makes triangle meshes in code: cubes, boxes with tiled faces,
planes, spheres and capsules, and `append` joins one mesh to another
placed by a matrix. `ww dense` cuts a boulder made this way into virtual
geometry directly, with `virtual_mesh` and `virtual_pages`, and draws it
with `Scene3D.upload_virtual` and `draw_virtual`.

## Assets in the repository

The sample models are from the Khronos glTF Sample Assets, the
three.js examples, Filmic Worlds and Poly Haven, each with its own
`LICENSE.md`; ambientCG's surface textures and 100STYLE's motion capture
are fetched by the script. [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)
lists every one with its credit and licence.
