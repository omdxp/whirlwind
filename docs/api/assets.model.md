<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# assets.model

A model: meshes, the images its materials read, the materials they're
drawn with, the parts that place a mesh in the model with a material,
and, for a model that moves, a skeleton and the clips animating it. A
model loads from glTF (`gltf`), and `ww cook` writes it as a cooked
file, which loads with no parsing: little-endian, a header, then each
mesh's floats, indices, joints, weights and shapes, each image's encoded
bytes, the materials, the parts, the skeleton, the clips, the shapes'
names, and the virtual parts, each with its cooked virtual mesh.

## VIRTUAL_TRIANGLES

```fun
pub const num VIRTUAL_TRIANGLES = 65536;
```

Triangles from which a model neither skinned nor shaped, its materials
plain, is drawn through virtualized geometry, as a scan is.

## Look

```fun
pub enum Look {
  Plain,
  Sea,
  Water,
  Cloth,
  Skin,
  Hair,
  Eye,
  Window,
  Ground,
  Crag,
  Leaf,
  Worn,
}
```

What a material's surface is, which says what its look parameters
hold: plainly metallic-roughness; the sea; flowing water; cloth, its
sheen's linear color and roughness; skin, how far light travels in it
before scattering, in metres, for red, green and blue; hair, its
highlights' tilt toward the root in radians and its roughness along the
strand; or an eye, its iris's and pupil's radii in texture coordinates
from the middle and how deep the iris sits behind the cornea; a window,
the size of the rooms behind it; or ground, two surfaces laid over the
world by where it lies and mixed as its texture coordinates say, the
index of the material that's its second, that of one whose picture is
laid over the world to tint it, and how far that reaches either side of
the world's middle in metres, 0 for none; or a crag, a mountain painted
whole with the relief of rock laid over it, the index of the material
that has the rock; or a leaf, which light on its far side comes through;
or worn, what's built and has stood in the weather, the index of the
material that's come over it and how it wears: 1 where its texture's v is 1
less half its height over the ground, 2 where it's a pattern not to be cut
into, 4 where it's laid over the world and its texture coordinates
say how worn it is and how dirty, and 8 where what's come over it keeps
to its joints and hollows, added up.
Shaders tell them apart by their number, in this order.

### Look.layered

```fun
pub layered() flag
```

Whether it's laid over the world from two materials, its own and the
one its first parameter numbers.

### Look.shader

```fun
pub shader() f32
```

The number shaders know the look by.

## LEAF_BROAD

```fun
pub const f32 LEAF_BROAD = 1;
```

What a leaf's look says it is in its first parameter: needles where it's
0, a broad leaf that turns with the season and falls, or grass.

## LEAF_BLADE

```fun
pub const f32 LEAF_BLADE = 2;
```

## look_from

```fun
pub fun look_from(num n) Look
```

The look shaders know by `n`, or plain for a number none has.

## ModelImage

```fun
pub compound ModelImage {
  Vec<u8> encoded;
  str     file;
  num     at;
}
```

An image a material reads, as its file held it: PNG or JPEG bytes; and
where those came from, `at` bytes into `file`, to be read from again, or
nil where that isn't known.

### ModelImage.source

```fun
pub source() str
```

The file its bytes came from, the caller's own copy, or nil.

### ModelImage.free

```fun
pub free()
```

### ModelImage.decode

```fun
pub decode() Result<Image, str>
```

The image's pixels, or why they can't be read.

## model_image

```fun
pub fun model_image(Vec<u8> encoded, str path, num at) ModelImage
```

The image whose bytes are `encoded`, from `at` bytes into the file at
`path`, or from nowhere to be read again when that's "".

## ModelMaterial

```fun
pub compound ModelMaterial {
  // Base color and alpha, multiplied by the base color texture.
  f32[4] color;
  // Multiplied by the blue and green of the metallic-roughness texture.
  f32    metallic;
  f32    roughness;
  // Light given off, multiplied by the emissive texture.
  f32[3] emissive;
  // How strongly the normal texture bends the surface.
  f32    normal_scale;
  num    base_texture;
  num    metal_rough_texture;
  num    normal_texture;
  num    emissive_texture;
  // What the surface is, and its parameters.
  Look   look;
  f32[4] look_params;
  // Cloth's sheen color, in red, green and blue, and roughness, in alpha,
  // multiplying its look parameters.
  num    sheen_texture;
  // Where alpha below this leaves no surface at all, as hair cut from a
  // card is; 0 for a surface alpha doesn't cut.
  f32    alpha_cutoff;
  // Whether both sides are drawn, its back lit as its front.
  flag   double_sided;
  // How many times finer than plain surfaces virtual geometry keeps it,
  // as foliage of fine needles and leaves wants to keep its outline: 1
  // for a plain surface.
  f32    detail;
}
```

A metallic-roughness material, as glTF describes one. Factors are
linear; each texture is an index into `images`, or -1 for none.

## ModelPart

```fun
pub compound ModelPart {
  // Index into `meshes`.
  num  mesh;
  // Index into `materials`, or -1 for the default.
  num  material;
  // Where the mesh sits in the model. A skinned mesh ignores it: its
  // joints place it.
  Mat4 world;
}
```

A mesh placed in the model.

## Lighter

```fun
pub compound Lighter {
  num mesh;
  f32 off;
}
```

The version of a mesh to draw in its place from farther off: an index
into the model's meshes, -1 for none, and how far in metres its surface
strays from the mesh as it was made.

## VirtualPart

```fun
pub compound VirtualPart {
  num           material;
  VirtualPages* pages;
  Vec3          lo;
  Vec3          hi;
}
```

Every mesh of a model drawn with one material, placed in the model and
cut into clusters at every level of detail, drawn only as finely as
it's seen: its material (-1 for the default), its pages, streamed from
the cooked model it was loaded from, and the box holding it.

## JointPose

```fun
pub compound JointPose {
  Vec3 t;
  Quat r;
  Vec3 s;
}
```

A joint's place relative to its parent: moved, then turned, then scaled.

## joint_pose_identity

```fun
pub fun joint_pose_identity() JointPose
```

## Skeleton

```fun
pub compound Skeleton {
  // Each joint's parent among the joints, -1 for a root.
  Vec<num>       parents;
  // From the model's space into each joint's own, as the mesh was bound.
  Vec<Mat4>      inverse_bind;
  // Each joint's pose when no clip moves it.
  Vec<JointPose> rest;
  // Where the roots hang in the model.
  Mat4           base;
}
```

The joints a skinned model's meshes bend with.

## CHANNEL_TRANSLATION

```fun
pub const num CHANNEL_TRANSLATION = 0;
```

What a channel of a clip moves: a joint's translation, rotation or
scale, or how far the model's shaped meshes blend toward each of their
shapes.

## CHANNEL_ROTATION

```fun
pub const num CHANNEL_ROTATION = 1;
```

## CHANNEL_SCALE

```fun
pub const num CHANNEL_SCALE    = 2;
```

## CHANNEL_WEIGHTS

```fun
pub const num CHANNEL_WEIGHTS  = 3;
```

## AnimChannel

```fun
pub compound AnimChannel {
  num      joint;
  num      path;
  // Holds each value until the next key rather than easing between them.
  flag     step;
  Vec<f32> times;
  Vec<f32> values;
}
```

One joint's translation, rotation or scale over time: a value for each
key, three floats a key, or four for a rotation. A channel of shape
weights has a float a key for each shape, and no joint.

## AnimClip

```fun
pub compound AnimClip {
  str              name;
  f32              duration;
  Vec<AnimChannel> channels;
}
```

A named animation: the channels moving joints, `duration` seconds long.

## Model

```fun
pub compound Model {
  Vec<MeshData>      meshes;
  // Each mesh's next lighter version, as `lighten` made them; empty when
  // none were made.
  Vec<Lighter>       lighter;
  Vec<ModelImage>    images;
  Vec<ModelMaterial> materials;
  Vec<ModelPart>     parts;
  // A skeleton has joints only when the model is skinned.
  Skeleton           skeleton;
  Vec<AnimClip>      clips;
  // The names of the shapes its shaped meshes blend toward, in order.
  Vec<str>           shapes;
  // Each joint's name, in the skeleton's order, "" for one with none.
  Vec<str>           joint_names;
  // Its parts drawn through virtualized geometry, as `virtualize` made
  // them.
  Vec<VirtualPart>   virtuals;
}
```

### Model.add_surface

```fun
pub add_surface(str dir) Result<num, str>
```

Adds a material made from the maps of a surface in directory `dir`:
`color.jpg`, `normal.jpg` and `roughness.jpg`, as ambientCG publishes
them, nothing metallic. Gives the material's index, or why the maps
couldn't be read.

### Model.bounds

```fun
pub bounds(Vec3* lo, Vec3* hi)
```

The corners of the box holding every part, in model space.

### Model.triangle_count

```fun
pub triangle_count() num
```

Triangles its parts draw, each part's mesh counted once a part.

### Model.merge_parts

```fun
pub merge_parts() flag
```

Merges its parts into one a material, each part's mesh placed as the
part places it, so it's drawn as few times as it has materials; when
it's neither skinned nor shaped, whose meshes must stay as they are.
Whether it merged any.

### Model.virtualize

```fun
pub virtualize() flag
```

Cuts the model into virtual parts, one a material, its meshes placed
as its parts place them, when it has `VIRTUAL_TRIANGLES` or more and
is neither skinned nor shaped. Parts whose material virtual meshes
can't show stay plain, merged into one part a material so they're
drawn as few times as there are such materials. Whether any part
was cut.

### Model.virtualize_from

```fun
pub virtualize_from(num triangles) flag
```

`virtualize` for a model with `triangles` or more: fewer is worth it
for one placed many times, each copy culled and simplified on the GPU.
A layered look is only drawn on virtual parts, so a model with one is
cut however small it is.

### Model.lighten

```fun
pub lighten() flag
```

Makes lighter versions of its meshes, each a quarter of the one
before, for drawing it from farther off: a crowd bends every vertex of
everyone in it each frame, and a garden has every leaf of every plant.
Whether it made any.

### Model.save

```fun
pub save(str path) Result<flag, Error>
```

Writes the model as a cooked file at `path`.

### Model.free

```fun
pub free()
```

### Model.find_joint

```fun
pub find_joint(str name) num
```

Which of the skeleton's joints is named `name`, or -1.

### Model.find_shape

```fun
pub find_shape(str name) num
```

Which of the model's shapes is named `name`, or -1.

### Model.clip

```fun
pub clip(str name) num
```

The clip named `name`, or -1.

## model_new

```fun
pub fun model_new() Model
```

## default_material

```fun
pub fun default_material() ModelMaterial
```

The material drawn when a part names none: light grey, rough, plain.

## srgb_to_linear

```fun
pub fun srgb_to_linear(f32 c) f32
```

The linear value of sRGB channel `c`, both 0 to 1.

## model_current

```fun
pub fun model_current(str path) flag
```

Whether the file at `path` is a model cooked as this build cooks them.

## model_load

```fun
pub fun model_load(str path) Result<Model, Error>
```

Loads the cooked model at `path`.
