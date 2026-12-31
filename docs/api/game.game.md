<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.game

A game: a scene file played in third person. The runtime opens the
window and the renderer, builds the scene's boxes into a physics world,
puts the player in it as the scene describes, walks them by the keys
(WASD relative to the camera, the arrows turning it, space jumping) and
follows them with the camera. Saving the scene file while it runs
rebuilds the level in place. What makes it a particular game is its
`Gameplay`: told when the game starts, each fixed step before the player
moves, and each frame once the world is drawn.

A game can be played together: one program hosts it, or a dedicated
server serves it with no window, and others join. The server owns the
world; each player's program moves its own player at once by predicting
where the server will put it, and draws everyone else and every crate
from the server's snapshots.

## GameDesc

```fun
pub compound GameDesc {
  str title;
  str scene;
  i32 width;
  i32 height;
}
```

How a game opens: its window's title and size, and the scene it plays,
as a path found beside the program or from where it runs.

## game_desc

```fun
pub fun game_desc(str title, str scene) GameDesc
```

## NetMode

```fun
pub enum NetMode {
  Solo,
  Host,
  Join,
}
```

How a game is played: alone, hosting it for others, or joining a host.

## NetPlay

```fun
pub compound NetPlay {
  NetMode mode;
  num     port;
  num     seats;
  str     address;
  str     directory;
  str     name;
  num     region;
}
```

Who plays a game and how they meet. Hosting, `port` is where (0 picks
one) and `seats` how many can play; joining, `address` is the host
("host:port"). `directory` ("host:port") is where a host lists the game
under `name`, and where a joiner with no address finds it by `name`
("" takes the first listed); "" for none. A host of a scene cut into
regions serves every region, or only `region` (counting from 0) when
it isn't -1, finding the other regions' servers in the directory.

## solo

```fun
pub fun solo() NetPlay
```

Played alone.

## MAX_GAME_PLAYERS

```fun
pub const num MAX_GAME_PLAYERS = 16;
```

The most players a game seats.

## PlayerControl

```fun
pub compound PlayerControl {
  Vec3 wish;
  flag jump;
  f32  turn;
  f32  throttle;
  f32  steer;
  flag hand_brake;
  flag get_in;
}
```

What the player is asked to do this step: which way to walk, in the
world, as far as 1 for flat out; whether to jump; and how far to turn
the camera, in radians. Driving, the accelerator from -1 (brake, then
reverse) to 1, the wheel from -1 to 1, and the hand brake; and whether
to get into the nearest car or out of the one driven. Set from the keys
before each step, for gameplay to change.

## Game

```fun
pub compound Game {
  // Its name, over the frame.
  str             title;
  Gfx             gfx;
  SceneRenderer*  renderer;
  // The models the scene's props show, and its city.
  PropModels      props;
  CityScene       city;
  PhysicsEngine*  physics;
  // How many bodies the physics world was opened with room for.
  num             body_room;
  // The scene's cars and their paint, the one the player drives or -1,
  // how far the player has driven, and what a car is drawn with.
  Vec<Vehicle>    cars;
  Vec<Vec3>       car_colors;
  num             driving;
  f32             driven;
  CarLook         car_look;
  // The scene's breakable boxes and how their pieces are drawn.
  DebrisLook      debris;
  // The scene as last loaded, and where it's read from.
  Scene           scene;
  str             scene_path;
  Vec<Block>      level;
  Poses           poses;
  Walker          player;
  Avatar          avatar;
  Mover*          moves;
  Mat4*           skin;
  MeshId          cube;
  // The camera's heading round the player, and the way the player last
  // walked, kept while it stands.
  f32             yaw;
  f32             facing;
  PlayerControl   control;
  // Lines gameplay adds under the title this frame, and why the scene
  // last failed to reload, shown until it does.
  Vec<str>        notes;
  str             reload_error;
  // Fixed steps and frames so far, and how many times the scene file has
  // been reloaded.
  num             steps;
  num             frames;
  num             reloads;
  // Played together: the servers this program hosts, if it does, each
  // with its own world and level; this player's client, nil when playing
  // alone; the prediction of its own player and where that's drawn; and
  // every other player as last drawn, and how each is posed and facing,
  // by the slot each was given.
  NetPlay         net;
  WorldHost*      server;
  GameClient*     client;
  Predictor*      predicted;
  Vec3            drawn;
  Vec<SeenPlayer> seen;
  PlayerSlots     slots;
  // The city's cars and walkers as the servers sent them.
  Vec<CityPose>   cars_seen;
  Vec<CityPose>   people_seen;
  Vec<Mover*>     others;
  Vec<f32>        others_facing;
  // The window's host, for the GPU's pass times; whether the profiler is
  // drawn over the frame, as F3 switches it, and whether F3 was down the
  // frame before; and what the network had carried by then.
  GfxHost*        host;
  flag            profile_shown;
  flag            f3_down;
  NetTraffic      traffic_seen;
  // The mods playing along, each in its own sandbox.
  ModRuntime*     mods;
}
```

A game in play, for its gameplay to read and change.

### Game.player_position

```fun
pub player_position() Vec3
```

Where the player's feet are.

### Game.at_the_wheel

```fun
pub at_the_wheel() flag
```

Whether the player drives a car.

### Game.distance_driven

```fun
pub distance_driven() f32
```

How far the player has driven, in metres.

### Game.online

```fun
pub online() flag
```

Whether the game is played over a network.

### Game.forward

```fun
pub forward() Vec3
```

Which way the camera faces, flat on the ground.

### Game.note

```fun
pub note(str line)
```

Shows `line` under the title this frame. The line is copied, so a
formatted one can be freed straight after.

### Game.key_down

```fun
pub key_down(Key key) flag
```

### Game.time

```fun
pub time() f64
```

Seconds since the game started.

### Game.near

```fun
pub near(Vec3 at, f32 radius) flag
```

Whether the player is within `radius` metres of `at`, measured from
the middle of their body, as a marker's reach is.

### Game.draw_box

```fun
pub draw_box(Vec3 at, Vec3 size, f32 yaw, Vec3 color)
```

Draws a box `size` across at `at`, turned `yaw` radians about up, in
`color`, this frame: for gameplay's own things, from `draw`.

## Gameplay

```fun
pub shape Gameplay {
  // Once the game is set up, before its first step.
  start(Game* g);
  // Each fixed step of `dt` seconds, with `g.control` set from the keys,
  // before the player moves by it. The player's pace is read from
  // `g.scene.player` after it, so it can be changed here.
  step(Game* g, f32 dt);
  // Each frame, after the world is drawn and before the text over it: add
  // lines with `g.note`.
  draw(Game* g);
}
```

What makes a game a particular one.

## GameStats

```fun
pub compound GameStats {
  num  frames;
  f64  seconds;
  Vec3 at;
  f32  driven;
  num  broken;
  str  error;
}
```

How a game run went: frames drawn, seconds, where the player ended,
how far they drove, how many things broke, and why it couldn't run, or
"".

## RunOptions

```fun
pub compound RunOptions {
  num  frames;
  flag uncapped;
  str  shot;
  str  trace;
  flag profile;
  str  mods;
}
```

How a game runs: `frames` above zero stops it after that many,
`uncapped` turns vsync off, a non-empty `shot` saves the last frame, a
non-empty `trace` writes a profile there that a trace viewer opens,
`profile` profiles it from the start, shown over the frame, and `mods`
names mods to load, `.wasm` files or folders of them split by commas,
besides those in a `mods` folder beside the program.

## run_options

```fun
pub fun run_options() RunOptions
```

Runs until the window closes, as it is, unprofiled, with the mods
beside the program.

## game_run

```fun
pub fun game_run(GameDesc* d, Gameplay play, RunOptions run) GameStats
```

Plays `d` alone by `play`, run as `run` says.

## game_play

```fun
pub fun game_play(GameDesc* d, Gameplay play, NetPlay net, RunOptions run) GameStats
```

Plays `d` by `play`, alone or together as `net` says, run as `run`
says.

## game_serve

```fun
pub fun game_serve(GameDesc* d, NetPlay net, f64 seconds) num
```

Serves `d`'s scene with no window, as `net` says (its port, seats, and
the directory to list it in), for `seconds` (0 for ever), saying who
comes and goes. The exit code: 0 once it has served, 1 when it couldn't.

## game_serve_main

```fun
pub fun game_serve_main(GameDesc* d, str[] args) num
```

A dedicated server's `main`: serves `d` with the options in `args`
(`-port N`, 4040 by default; `-seats N`, 8; `-directory HOST:PORT` and
`-name NAME` to be listed; `-region N` to serve only that region of a
scene cut into regions, counting from 1, finding the others in the
directory; `-seconds S` to stop after that long).

## game_main

```fun
pub fun game_main(GameDesc* d, Gameplay play, str[] args) num
```

A game's `main`: plays `d` by `play` with the options in `args`
(`-frames N`, `-uncapped`, `-shot FILE`, `-size WxH`, `-record FILE` with
what `record_flags` lists; `-trace FILE` to
write a profile a trace viewer opens, `-profile` to show where the time
goes as it plays and say so once it ends, F3 showing or hiding it; `-host` with
`-port N` and `-seats N` to host it, `-join HOST:PORT` to join a host,
and `-directory HOST:PORT` with `-name NAME` to list a hosted game or
find one to join), says how it went, and returns the exit code: 0 when
it ran, 3 when it couldn't start, as on a machine with no display or no
usable GPU, 2 for options it can't read, and 1 when what it was asked to
record couldn't be.
