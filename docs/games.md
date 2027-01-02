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
  whirlwind = { git = "https://github.com/omdxp/whirlwind", path = "src/whirlwind", tag = "v0.3.1" }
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
holds, which takes any model's triangles, boxes and pillars, and off what
moves, put afresh in `geometry/movers` each step:

```fun
Solids solids = solids_new(2);
solids.add_model(&town, mat4_identity());
solids.ready();
Movers movers = movers_new();
Drone drone = drone_new(vec3(0, 10, 0), 0, 0);

// Each step.
movers.clear();
movers.add(upright(walker.at, 0.3, 1.8, walker.velocity));
drone.step(DroneInput{forward = 1, turn = in.axis("turn")}, dt, &solids, &movers, ground);
```

`game/play_area` is the part of a world that's played in, with a ceiling
and no walls. `Bounds.step` says when a player is out of it, how many
seconds they have to turn back, how far gone they are, and when to bring
them back; `renderer.weak_signal(bounds.lost, seconds)` breaks the picture
up by it.

## Pausing, options and controls

`game/pause` is a whole pause menu: going on, the options, the controls and
changing them, whatever the game adds, who's to thank, and quitting. `game/options` is what
it changes. It begins at what suits the machine: the screen's own size, a
picture as good as the GPU has the memory and the means for, and as much of
it drawn as keeps 60 frames a second. Only what the player changed is saved,
so Reset, or another machine, goes back to that.

```fun
Options options = options_new("My game", gfx, 60);
options.suit(gfx);
options.load();
load_bindings(&input, &options.settings);
options.prepare(renderer); // before any model's uploaded
PauseMenu menu = pause_menu(gfx, &options, &input);

// Each frame, the menu last. The world stands still while `menu.open`.
options.apply(gfx, renderer, &input);
options.apply_sound(&audio, menu.world, menu.world);
fit menu.step(gfx, gfx.frame_time()) {
  .Quit -> { gfx.quit(); }
  _     -> {}
}
```

Beside the graphics settings the menu shows how full the GPU's memory and the
machine's are, and how much of each the game holds. It moves as they're
changed, with nothing to restart: Textures are most of it, then Upscaling and
Detail, and Quality sets Textures and Detail with the rest. What costs speed
and not memory says so.

Upscaling on Automatic draws as much of the picture as lets the game keep up
with the screen while it stays sharp, and as much as keeps 60 frames a second
beyond that.

A game's own settings go in `options.settings` with `choice`, `switch_on` or
`slider`, before `load`. `input.tell("jump", "Jump")` puts an action among
those a player can bind, and `input.keep_as_usual()` keeps what's bound as
what Reset goes back to.

`menu.credit("Music", "Her Name", "CC BY 4.0")` thanks somebody, and gives the
menu a page of credits. It's a good place for what asks to be named.

`ui/prompts` says what the controls do, by the keys, or by the buttons of the
gamepad in the player's hands, going over as they touch one or the other. Its
icons are part of the engine's font, and stand in for a game's font that has
none:

```fun
Prompts told = prompts(gfx, &input, 18);
told.add("jump", "jump");
told.draw(40, 40, 1);
told.free();
```

`game/map` is a map in relief: small and round in a corner, turning with the
player, and a page of its own to look round, mark a place on and find
yourself. `world/relief` lays it out from the land and the models standing on
it, once, and `pixels` can be kept to load the next time:

```fun
ReliefMap laid = relief_map(west, north, 1, across, down, lowest);
laid.lay(&land, sea_level);
laid.build(&town, mat4_identity());
GameMap map = game_map(gfx, &laid, laid.pixels(), area);
map.add_place("The harbour", vec3(120, 0, -40));

// Each frame, after everything else is drawn.
if map.open {
  menu.wait(gfx, dt);
  _ = map.step(gfx, MapFocus{at = player, yaw = facing}, dt);
} else {
  map.draw_small(gfx, corner, MapFocus{at = player, yaw = facing}, dt);
}
```

`map.show` opens the page, `map.sky` gives it the hour and the season, and
`map.mark` is where the player's going.

`game/autosave` keeps a game for the next time to go on from: numbers by name,
in a file of the player's own, written every so often and whenever the game
says. `ui/saving` is the mark that shows it's being done:

```fun
Autosave kept = autosave("My game");
SavingMark mark = saving_mark(gfx, emblem_line);
if kept.load() {
  player.x = kept.number("x", 0);
}

// Each frame, and on pausing and quitting.
if kept.due(dt) {
  kept.put("x", player.x);
  if kept.changed && len(kept.save()) == 0 {
    mark.show();
  }
}
mark.draw(gfx, gfx.width() - 80, gfx.height() - 80, dt);
```

`game/haptics` shakes the gamepad: `strike` for a knock, `hum` for what goes
on, and `push_back` for a trigger that resists, where a pad has those.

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
