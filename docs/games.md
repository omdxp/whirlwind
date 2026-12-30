# Games

A game is a Fun package that depends on the engine. The engine's game
runtime does what every game here needs: it opens the window and the
renderer, builds the scene into a physics world, walks the player, draws
them and follows them with the camera, and plays alone, hosted or
joined. The game says what makes it itself, in its gameplay. The
[tutorial](tutorial.md) makes one start to finish.

## A new game

`ww new NAME [-in DIR]` makes one in `DIR/NAME`:

- `fun.toml`, with two programs, the game and its dedicated server, and
  one dependency, the engine:

  ```toml
  [deps]
  whirlwind = { git = "https://github.com/omdxp/whirlwind", path = "src/whirlwind", tag = "v0.1.0" }
  ```

  Made by a `ww` built in a checkout, it's the `path` of that checkout's
  `src/whirlwind` instead, so a change to the engine shows in the game.
- `src/main.fn`, which describes the game and hands it to the runtime:

  ```fun
  fun main(str[] args) num {
    GameDesc game = game_desc("hop", "scenes/main.toml");
    Play play = play_new();
    ret game_main(&game, &play, args);
  }
  ```

- `src/play.fn`, the gameplay.
- `src/server.fn`, which serves the same scene with no window through
  `game_serve_main`.
- `scenes/main.toml`, the level and who it's played as; see
  [Scenes](scenes.md).
- `assets/models/fox`, the model it's played as.

## The icon

Put a PNG at `assets/icon.png`, square and 256 or more across, and the
game's windows, their taskbar button and, once packaged, its `.exe` show
it. Without one they show Whirlwind's. `set_icon(path)` before the game
opens its window picks another picture.

## Gameplay

The runtime takes the gameplay as a `Gameplay`, a shape with three
methods:

```fun
pub shape Gameplay {
  start(Game* g);
  step(Game* g, f32 dt);
  draw(Game* g);
}
```

`start` runs once the game is set up, before its first step. `step` runs
each fixed step of `dt` seconds, with `g.control` already set from the
keys, before the player moves by it; the player's pace is read from
`g.scene.player` after it, so it can be changed here. `draw` runs each
frame after the world is drawn and before the text over it.

What gameplay reads and changes is the `Game`:

- `g.scene`: the scene as last loaded, its boxes, props, markers, cars
  and player. Saving the scene file while the game runs reloads it.
- `g.near(at, radius)`: whether the player is within `radius` of `at`.
- `g.player_position()`, `g.forward()` and `g.at_the_wheel()`: where the
  player is, the way the camera faces, and whether they're driving.
- `g.key_down(key)` and `g.control`: the keys, and what they've been
  turned into this step.
- `g.time()`: seconds since the game started.
- `g.online()`: whether it's played together, when a server owns where
  the player is.
- `g.draw_box(at, size, yaw, color)`: a box drawn this frame; `g.renderer`
  draws anything else, as [Rendering](rendering.md) describes.
- `g.note(line)`: a line of text over the frame.
- `g.physics` and `g.player`: the physics world and the player's walker,
  for gameplay that moves things itself.

Gameplay can time its own work with `prof_zone("name")` and the zone's
`end()`, shown with the runtime's own in the [profiler](profiling.md).

## Looking and flying

A game with a loop of its own reads its controls by name through `input`:
keys, the mouse and a gamepad bound to one action each. While
`gfx.hold_mouse(true)` holds the mouse it's hidden and never runs out of
room, and a look turns by it, or by a stick, in radians a frame:

```fun
Input in = input_new();
in.bind_axis("right", .A, .D, .LeftX);
in.bind_look("turn", false, .RightX);
in.bind_look("tilt", true, .RightY);
```

`game/drone` flies a drone by those: it gathers speed, slides to a stop,
leans, and carries a camera on a gimbal. It bumps off what `geometry/solids`
holds, which takes any model's triangles, boxes and pillars:

```fun
Solids solids = solids_new(2);
solids.add_model(&town, mat4_identity());
solids.ready();
Drone drone = drone_new(vec3(0, 10, 0), 0, 0);
drone.step(DroneInput{forward = 1, turn = in.axis("turn")}, dt, &solids, ground);
```

`game/play_area` is the part of a world that's played in, with a ceiling
and no walls. `Bounds.step` says when a player is out of it, how many
seconds they have to turn back, how far gone they are, and when to bring
them back; `renderer.weak_signal(bounds.lost, seconds)` breaks the picture
up by it.

## Running

In the game's directory, `ww run` cooks every model under `assets/` that
changed into `cooked/`, builds the game with `fun build`, puts the
engine's font and Jolt's library beside it, and plays it. Options after
`run` go to the game: `ww run -frames 600 -shot last.png` stops after 600
frames and saves the last. `ww cook` only cooks.

The game finds its files beside its executable first, then where it
runs, so the same layout works [packaged](packaging.md). Played
together, `ww run -host` hosts it, `ww run -join HOST:PORT` joins, and
`ww serve` runs its dedicated server; see [Playing
together](multiplayer.md).

## Hot reload

The engine's own `ww walk -hot` plays its gameplay from a shared library,
`walkplay`, swapped in on every `fun build walkplay` while the walk keeps
running, its state intact. A fresh copy loads once a rebuild settles, and
a library built from an older layout of the gameplay's state is refused.
`hotlib` is the module behind it.
