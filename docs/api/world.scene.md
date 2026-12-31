<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.scene

A level as data: where the player starts, the boxes it's built from, and
the stops a character tours when nobody steers it. Saved and loaded as
TOML, so a level is edited in a text editor, or by tools that write the
same file:

name = "walk"
spawn = [0, 0, 5]
tour = [[2, 0, 0], [11, 2, 0]]

[[box]]
name = "ground"
at = [0, -0.5, 0]
size = [80, 1, 80]
color = [0.42, 0.5, 0.38]

A box may also say `turn = [x, y, z]` (degrees about each axis, applied
x, then y, then z), `moves = true` for one physics pushes about, `mass`
in kilograms and `friction`; and `breaks = N` for one that breaks into
that many pieces when something hits it faster than `strength` metres a
second (6 unless it says).

A large world adds rolling ground, made from noise and streamed in
cells around players rather than built whole:

[terrain]
seed = 11
height = 60
scale = 700
octaves = 6
cells = 16
cell_size = 256

A city grows from a seed, `size` metres across and centred on the
origin, its ground, streets and buildings solid, with as many cars and
people as it asks for; a `[[lot]]` changes
what the lot holding a point holds: "building", "park" or "empty", and
for a building its storeys and walls ("brick", "plaster" or "concrete"):

[city]
seed = 7
size = 600
cars = 300
people = 800

[[lot]]
at = [40, -25]
holds = "building"
storeys = 12
wall = "plaster"

A world shared by many players may be split into regions, each served
by its own server, along lines across x and z:

[regions]
x = [50]
z = [70]

## MATTE

```fun
pub const f32 MATTE = 0.6;
```

The roughness of a box's everyday matte surface.

## SceneBox

```fun
pub compound SceneBox {
  str  name;
  // Its middle, and its full size along each axis.
  Vec3 at;
  Vec3 size;
  // Degrees about x, y and z.
  Vec3 turn;
  // sRGB.
  Vec3 color;
  // How metallic and how rough its surface is, from 0 to 1: 0 and `MATTE` for
  // the everyday matte look, a low roughness polishing it.
  f32  metallic;
  f32  roughness;
  flag moves;
  // Kilograms; 0 for what its size weighs as water.
  f32  mass;
  f32  friction;
  // How many pieces it breaks into, 0 for one that never breaks, and how
  // fast something must hit it to, in metres a second.
  num  breaks;
  f32  strength;
}
```

### SceneBox.rotation

```fun
pub rotation() Quat
```

Its rotation, from `turn`.

## SceneProp

```fun
pub compound SceneProp {
  str  name;
  str  model;
  Vec3 at;
  Vec3 turn;
  f32  scale;
  flag solid;
}
```

A model placed in the scene: `model` is the glTF or cooked model, its
own origin put at `at`, turned `turn` degrees about x, y and z as a box
is, and `scale` times its own size. A solid one stands in the physics
world as a still box around it.

### SceneProp.rotation

```fun
pub rotation() Quat
```

Its rotation, from `turn`, as a box's.

### SceneProp.placement

```fun
pub placement() Mat4
```

Where it sits in the world.

## SceneCar

```fun
pub compound SceneCar {
  Vec3 at;
  f32  yaw;
  Vec3 color;
}
```

A car parked in the scene, for the player to get into and drive: where
it stands, which way it faces (degrees round from +x toward -z), and its
paint, in sRGB.

## SceneMarker

```fun
pub compound SceneMarker {
  str  kind;
  Vec3 at;
  f32  radius;
}
```

A spot gameplay looks for, drawn by nothing itself: `kind` is what
gameplay asks for ("coin", "goal"), and the player is at it within
`radius` metres of `at`.

## SceneTerrain

```fun
pub compound SceneTerrain {
  num seed;
  f32 height;
  f32 scale;
  num octaves;
  num cells;
  f32 cell_size;
}
```

Rolling ground: `cells` by `cells` cells, `cell_size` metres across,
centred on the origin, its heights from noise with `seed` rising and
falling about `height` metres over hills about `scale` apart, `octaves`
layers of detail deep.

## SceneCity

```fun
pub compound SceneCity {
  num seed;
  f32 size;
  num cars;
  num people;
}
```

A city grown from `seed`, `size` metres across, centred on the origin,
`cars` driving its streets and `people` walking its pavements.

## SceneLot

```fun
pub compound SceneLot {
  f32 x;
  f32 z;
  str holds;
  num storeys;
  str wall;
}
```

A hand edit to the city: the lot holding `x`, `z` holds `holds`
("building", "park" or "empty"), and a building there rises `storeys`
with walls of `wall` ("brick", "plaster" or "concrete").

## LOT_HOLDS

```fun
pub const str[3] LOT_HOLDS = ["building", "park", "empty"];
```

What a lot may hold, and what a building's walls may be, as a scene
names them.

## LOT_WALLS

```fun
pub const str[3] LOT_WALLS = ["brick", "plaster", "concrete"];
```

## ScenePlayer

```fun
pub compound ScenePlayer {
  str      model;
  str      motion;
  f32      height;
  str      idle;
  Vec<str> gaits;
  Vec<f32> gait_speeds;
  f32      body_height;
  f32      radius;
  // Meters a second flat out, how fast a jump leaves the ground, and how
  // quickly it reaches the speed it's asked for: higher is snappier.
  f32      walk_speed;
  f32      jump_speed;
  f32      grip;
  // Radians a second the camera turns, and how far behind and above the
  // player it sits.
  f32      turn_speed;
  f32      camera_distance;
  f32      camera_height;
}
```

Who a scene is played as, and how they move. `model` is the glTF or
cooked model they're drawn as, stood `height` meters tall, or "" for a
plain box; `idle` names the clip it plays standing still, and `gaits`
those it blends through as it moves, at the speeds in `gait_speeds`.
Or `motion` names a folder of motion capture, and the player is a plain
body over its skeleton moved by motion matching, at its own size. The
body that walks the world is `body_height` tall and `radius` wide.

## Scene

```fun
pub compound Scene {
  str              name;
  Vec3             spawn;
  Vec<SceneBox>    boxes;
  Vec<SceneProp>   props;
  Vec<SceneMarker> markers;
  Vec<SceneCar>    cars;
  Vec<Vec3>        tour;
  flag             has_terrain;
  SceneTerrain     terrain;
  flag             has_city;
  SceneCity        city;
  Vec<SceneLot>    lots;
  // Where the world is cut into regions, each its own server's: lines at
  // these x and these z, in rising order; none for one region.
  Vec<f32>         region_x;
  Vec<f32>         region_z;
  ScenePlayer      player;
}
```

### Scene.to_toml

```fun
pub to_toml() str
```

The scene as TOML text.

### Scene.save

```fun
pub save(str path) str
```

Writes the scene to `path`; why it failed, or "".

### Scene.free

```fun
pub free()
```

## scene_player

```fun
pub fun scene_player() ScenePlayer
```

A player drawn as a plain box, moving as a person walks.

## scene_new

```fun
pub fun scene_new(str name) Scene
```

## scene_box

```fun
pub fun scene_box(str name, Vec3 at, Vec3 size, Vec3 color) SceneBox
```

A still box named `name` at `at`, `size` across, in `color`, with
everyday friction.

## scene_prop

```fun
pub fun scene_prop(str name, str model, Vec3 at) SceneProp
```

A solid prop named `name` showing `model` at `at`, at its own size.

## turn_quat

```fun
pub fun turn_quat(Vec3 turn) Quat
```

The rotation `turn` degrees about x, y and z make, x first.

## vec3_of

```fun
pub fun vec3_of(TomlValue v, Vec3* out) flag
```

The three numbers of array `v` as a vector; false when it isn't one.

## scene_parse

```fun
pub fun scene_parse(str text, str origin) Result<Scene, str>
```

Reads a scene from TOML `text`; `origin` names it in errors.

## scene_load

```fun
pub fun scene_load(str path) Result<Scene, str>
```

Reads the scene at `path`.
