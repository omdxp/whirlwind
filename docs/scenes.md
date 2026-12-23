# Scenes and the editor

A scene is a level as data: a TOML file a person or a tool can edit. A
game plays one (`scenes/main.toml` in a new game), `ww walk -scene FILE`
walks one, and `ww edit` edits one. Saving it while it's played rebuilds
the level in place; a file that doesn't read leaves the level as it was
and says why over the frame.

Positions are metres, with y up. Turns are degrees about x, y and z.
Colours are sRGB, each 0 to 1.

## The scene

```toml
name = "main"
spawn = [0.0, 0.0, 6.0]
tour = [[7.4, 0.0, 5.7], [95.5, 0.0, 5.7]]
```

| Key | What it is |
|---|---|
| `name` | The scene's name. |
| `spawn` | Where the player starts. |
| `tour` | Stops a player left alone walks between, as `ww walk` and bots do. |

## Boxes

```toml
[[box]]
name = "crate 1"
at = [-4.0, 0.4, -2.0]
size = [0.8, 0.8, 0.8]
color = [0.8, 0.6, 0.3]
moves = true
```

| Key | Default | What it is |
|---|---|---|
| `name` | `""` | A name the editor shows and selects it by. |
| `at` | required | Its middle. |
| `size` | required | Its full size along x, y and z. |
| `turn` | `[0, 0, 0]` | Degrees about x, y and z. |
| `color` | `[0.6, 0.6, 0.6]` | Its colour. |
| `metal` | `0` | How metallic its surface is, 0 to 1. |
| `rough` | `0.6` | How rough, 0.04 to 1: low is polished. |
| `moves` | `false` | Whether it moves when pushed, as a crate; otherwise it stands still. |
| `mass` | `0` | Kilograms; 0 for what its size weighs as water. |
| `friction` | `0.7` | From 0, ice, up; 0.5 is wood on wood. |
| `breaks` | `0` | How many pieces it breaks into, up to 64; 0 never breaks. |
| `strength` | `6` | How fast something must hit it to break it, in metres a second. |

A box with `breaks` is cut into convex pieces ahead of time and shatters
into them when hit harder than its strength; see
[Physics](physics.md#destruction).

## Props

```toml
[[prop]]
name = "boulder"
model = "assets/models/coast-rocks/coast_rocks_05.gltf"
at = [60.0, 0.1, 20.0]
turn = [0.0, 30.0, 0.0]
```

| Key | Default | What it is |
|---|---|---|
| `name` | `""` | A name the editor shows. |
| `model` | required | A glTF, glb or cooked model. Its cooked form under `cooked/` is used when there is one. |
| `at` | required | Where the model's own origin goes. |
| `turn` | `[0, 0, 0]` | Degrees about x, y and z. |
| `scale` | `1` | Times its own size. |
| `solid` | `true` | Whether it stands in the physics world, as a still box fitted round it. |

A detailed model, a scan say, is drawn through virtualized geometry; see
[Models and scans](models.md).

## Markers

```toml
[[marker]]
kind = "coin"
at = [-2.0, 0.75, 3.0]
radius = 0.6
```

A marker is a spot gameplay looks for, drawn by nothing itself. `kind` is
what gameplay asks for, `at` where it is, and the player is at it within
`radius` metres (0.75 by default), as `g.near` tells.

## Cars

```toml
[[car]]
at = [13.6, 0.0, 40.0]
yaw = 90.0
color = [0.12, 0.2, 0.42]
```

A car parked for the player to get into and drive: E gets in and out,
WASD drives, space is the hand brake. `yaw` is degrees round from +x
toward -z; `color` its paint (deep red by default).

## The player

```toml
[player]
model = "assets/models/fox/Fox.gltf"
height = 0.9
idle = "Survey"
gaits = ["Walk", "Run"]
gait_speeds = [1.5, 4.5]
body_height = 1.0
radius = 0.3
```

| Key | Default | What it is |
|---|---|---|
| `model` | none | The glTF or cooked model they're drawn as; with neither it nor `motion`, a plain box. |
| `height` | `1.8` | How tall the model is stood. |
| `idle` | none | The clip it plays standing still. |
| `gaits`, `gait_speeds` | none | Clips it blends through as it moves, and the speeds each plays at, rising. |
| `motion` | none | A folder of motion capture: the player is a plain body moved by [motion matching](animation.md#motion-matching). |
| `body_height`, `radius` | `1.8`, `0.3` | The capsule that walks the world. |
| `walk_speed` | `4.5` | Metres a second flat out. |
| `jump_speed` | `4.5` | How fast a jump leaves the ground. |
| `grip` | `12` | How quickly they reach the speed they're asked for: higher is snappier. |
| `turn_speed` | `1.8` | Radians a second the camera turns. |
| `camera_distance`, `camera_height` | `6`, `2.2` | How far behind and above the player the camera sits. |

## Ground

```toml
[terrain]
seed = 3
height = 40.0
scale = 500.0
```

Rolling ground from noise, the same on every machine: `cells` by `cells`
cells (16), `cell_size` metres across (256), centred on the origin, rising
and falling about `height` metres over hills about `scale` apart,
`octaves` layers of detail deep (5). It's streamed in round the player;
see [Worlds](worlds.md).

## A city

```toml
[city]
seed = 7
size = 600.0
cars = 300
people = 800

[[lot]]
at = [30.0, 20.0]
holds = "building"
storeys = 24
wall = "plaster"
```

`[city]` grows a city from `seed`, `size` metres across (100 or more),
centred on the origin, with `cars` driving its streets and `people`
walking its pavements. Each `[[lot]]` edits the lot holding the point `at`
(x and z) by hand: it `holds` a `"building"`, a `"park"` or nothing
(`"empty"`); a building rises `storeys` (4, up to 60) with walls of
`"brick"`, `"plaster"` or `"concrete"`. See [Worlds](worlds.md#cities).

## Regions

```toml
[regions]
x = [30.0]
z = [25.0]
```

Cuts the world into regions along lines at these x and these z, in rising
order, each region served by a server of its own when played together;
see [Playing together](multiplayer.md#regions).

## The editor

`ww edit` opens a game's `scenes/main.toml` in its directory, the walk's
level elsewhere, or `-scene FILE`. `-select NAME` selects a box, prop or
marker by name to begin with, or a city's lot as `lot:X,Z`.

- Click to select a box, prop, marker, the player's start or a tour
  stop, or pick one from the list on the left; with a city, click a lot.
- Drag the handles to change it: W shows the handles that move it, E
  those that turn it, R those that size it. Moves snap to a quarter metre
  and turns to fifteen degrees while snapping is on, which G toggles.
- Type into the inspector on the right, or drag its numbers, for
  position, turn, size, colour, weight, friction and whether it moves; a
  prop's model is picked from those under `assets/`, and the player's
  body, pace and look.
- N adds a box, `Add marker` and `Add tour stop` add those, Ctrl+D copies
  and Delete deletes.
- Ctrl+Z undoes and Ctrl+Y or Ctrl+Shift+Z redoes, a whole drag as one
  step. Ctrl+S saves.
- F5 plays the game beside the editor, rebuilding its level on each save.
- Right-drag turns the view, middle-drag or Shift+right-drag slides it,
  the wheel zooms, F frames what's selected, and `Frame all` shows the
  whole scene.

A lot edited in the inspector rebuilds only the city's cells it changed.
