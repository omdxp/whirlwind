# Tutorial: a game start to finish

This makes a small game with Whirlwind, changes how it plays and what its
level holds, plays it with others, and packages it to hand out. It takes
the game `ww new` makes, where you take every gold coin and then reach the
goal, and puts it against the clock.

CI builds this tutorial's game on every change to the engine: it makes a
new game, writes the `src/play.fn` this page ends with and the additions to
the level it shows, checks every piece of code shown here is in it, then
packages it, serves it and joins it. So what's here is what works.

Build Whirlwind first, as [Building](building.md) says, with `ww` on your
`PATH` or called by its path.

## Make the game

```sh
ww new hop
cd hop
ww run
```

`ww new hop` makes a game called hop in a new directory: a Fun package
that depends on the engine: this checkout when `ww` was built in one, or
the same version from git for a released `ww`. `ww run` cooks its models,
builds it and plays it. WASD walks the fox relative to the camera, the
arrow keys turn the camera, space jumps and R starts over. Take the five
coins, then reach the post past the ramp.

What it made:

- `fun.toml`: the package, its dependency on the engine, and its two
  programs, the game and its dedicated server.
- `src/main.fn`: opens `scenes/main.toml` through the engine's game
  runtime, which builds the level, walks the player and follows them with
  the camera.
- `src/play.fn`: the gameplay, what makes it this game.
- `src/server.fn`: the same game served to players with no window.
- `scenes/main.toml`: the level, and who it's played as.
- `assets/models/fox`: the fox it's played as.

## How gameplay works

`src/play.fn` holds a `Play`, which implements the engine's `Gameplay`
shape. The runtime tells it three things: `start` once the game is set
up, `step` each fixed step before the player moves, and `draw` each frame
once the world is drawn. Each is handed the `Game`, which holds the scene
as loaded (`g.scene`), the player, the physics world, the renderer, and
helpers: `g.near` says whether the player is within a distance of a
point, `g.draw_box` draws a box this frame, and `g.note` adds a line of
text over it.

The coins and the goal are the scene's markers: spots of a kind gameplay
looks for, which draw nothing themselves. `step` takes a coin when the
player is near one and wins at the goal once every coin is taken; `draw`
draws each coin as a spinning gold box and the goal as a post.

## Race the clock

The game gets a minute to win. `Play` keeps the seconds left, and whether
they ran out first:

```fun
  // Seconds left, and whether they ran out before the goal was reached.
  f32 left;
  flag lost;
```

A constant says how long a game lasts, starting over winds the clock back,
and a new `Play` starts with it full:

```fun
// Seconds to take every coin and reach the goal.
const f32 TIME_LIMIT = 60;
```

```fun
    self.left = TIME_LIMIT;
    self.lost = false;
```

Each step runs the clock down until the game is won or lost, and once
it's lost no more coins are taken:

```fun
    // The clock runs until the game is won or lost.
    if !self.won && !self.lost {
      self.left -= dt;
      if self.left <= 0 {
        self.left = 0;
        self.lost = true;
      }
    }
    if self.lost {
      ret;
    }
```

And each frame says how long is left, or that it ran out:

```fun
    } elif self.lost {
      g.note("Out of time! R tries again");
```

```fun
      str line = format(
        "coins {num} of {num}{str}, {num} seconds left",
        self.got,
        self.coins,
        self.got == self.coins ? ", now reach the goal" : "",
        ceil_f32(self.left) as num
      );
```

This is the whole of `src/play.fn` with those changes:

```fun
// src/play.fn
// What makes this game: gold coins around the level are taken by walking
// into them, and once they're all taken, reaching the goal wins, all
// within a minute. The coins and the goal are the scene's markers, of
// kinds "coin" and "goal", placed in the editor (`ww edit`). R starts
// over when playing alone.

use deps.whirlwind.game.game;
use deps.whirlwind.world.scene;
use deps.whirlwind.math.vmath;
use std.io;
use std.math;
use std.string;
use std.vec;
use std.c.mem;

// Seconds to take every coin and reach the goal.
const f32 TIME_LIMIT = 60;

pub compound Play {
  // Which markers are taken coins, by their place among the scene's.
  Vec<flag> taken;
  num coins;
  num got;
  flag won;
  // Seconds left, and whether they ran out before the goal was reached.
  f32 left;
  flag lost;
}

pub fun play_new() Play {
  Play p = Play{coins = 0, got = 0, won = false, left = TIME_LIMIT, lost = false};
  p.taken.init(8);
  ret p;
}

impl Play {
  // Puts every coin back, counted from the scene as it is now, and winds
  // the clock back.
  restart(Game* g) {
    self.taken.clear();
    self.coins = 0;
    for m : g.scene.markers {
      self.taken.push(false);
      if equals(m.kind, "coin") {
        self.coins += 1;
      }
    }
    self.got = 0;
    self.won = false;
    self.left = TIME_LIMIT;
    self.lost = false;
  }
}

impl Play as Gameplay {
  start(Game* g) {
    self.restart(g);
  }

  step(Game* g, f32 dt) {
    // Saving the scene while the game runs can add coins or take some away.
    if self.taken.len() != g.scene.markers.len() {
      self.restart(g);
    }
    // Played together, the server owns where the player is.
    if !g.online() && g.key_down(.R) {
      g.player.reset(g.physics, g.scene.spawn, vec3_splat(0));
      self.restart(g);
    }
    // The clock runs until the game is won or lost.
    if !self.won && !self.lost {
      self.left -= dt;
      if self.left <= 0 {
        self.left = 0;
        self.lost = true;
      }
    }
    if self.lost {
      ret;
    }
    num i = 0;
    for i < g.scene.markers.len() {
      SceneMarker m = g.scene.markers.get(i);
      if equals(m.kind, "coin") && !self.taken.get(i) && g.near(m.at, m.radius) {
        self.taken.set(i, true);
        self.got += 1;
      }
      if equals(m.kind, "goal") && self.got == self.coins && g.near(m.at, m.radius) {
        self.won = true;
      }
      i += 1;
    }
  }

  draw(Game* g) {
    f32 now = g.time() as f32;
    num i = 0;
    for i < g.scene.markers.len() {
      SceneMarker m = g.scene.markers.get(i);
      if equals(m.kind, "coin") && !self.taken.get(i) {
        // Coins spin and bob, each a little out of step with the rest.
        f32 bob = sin_f32(now * 3 + (i as f32)) * 0.1;
        g.draw_box(m.at + vec3(0, bob, 0), vec3(0.5, 0.5, 0.12), now * 2 + (i as f32), vec3(1, 0.78, 0.2));
      }
      if equals(m.kind, "goal") {
        // A post that turns green once every coin is taken.
        Vec3 color = self.got == self.coins ? vec3(0.3, 0.9, 0.4) : vec3(0.45, 0.45, 0.5);
        g.draw_box(vec3(m.at.x(), 1, m.at.z()), vec3(0.25, 2, 0.25), 0, color);
        g.draw_box(vec3(m.at.x() + 0.4, 1.75, m.at.z()), vec3(0.6, 0.4, 0.06), 0, color);
      }
      i += 1;
    }
    if self.won {
      g.note("Every coin taken and the goal reached: you win! R plays again");
    } elif self.lost {
      g.note("Out of time! R tries again");
    } else {
      str line = format(
        "coins {num} of {num}{str}, {num} seconds left",
        self.got,
        self.coins,
        self.got == self.coins ? ", now reach the goal" : "",
        ceil_f32(self.left) as num
      );
      defer free(line);
      g.note(line);
    }
    g.note("WASD walks, the arrows turn, space jumps, R starts over");
  }
}
```

`ww run` again builds and plays it with the clock running.

## Change the level

The level is `scenes/main.toml`, a file you can edit by hand or in the
editor. Its `[[box]]` entries are the ground, steps, ledge, ramp and
crates: a box has a middle (`at`), a full size along x, y and z, a turn in
degrees, a colour, and moves when `moves = true`, as a crate is shoved.
Its `[[marker]]` entries are the coins and the goal.

Add a platform out beyond the crates with a sixth coin on it, high enough
to need the jump:

```toml
# Added to scenes/main.toml
# A platform past the crates, a jump up, with a coin on top.
[[box]]
name = "platform"
at = [-8.0, 0.5, 2.0]
size = [2.5, 1.0, 2.5]
color = [0.6, 0.55, 0.62]
friction = 0.7

[[marker]]
kind = "coin"
at = [-8.0, 1.75, 2.0]
radius = 0.6
```

Save the file while the game runs and the level rebuilds in place; the
count of coins goes up to six. If the file doesn't read, the game keeps
the level it had and says why over the frame.

The editor does the same by hand:

```sh
ww edit
```

Click a box, a marker or the player's start to select it, drag the
handles to move, turn or size it, or type its numbers in the inspector.
`Add box` and `Add marker` place new ones, Ctrl+S saves and F5 plays the
game beside the editor. [Scenes and the editor](scenes.md) lists
everything a scene can hold.

## Play together

```sh
ww run -host
```

plays the game and hosts it for others on port 4040. On another machine,
or another terminal on this one:

```sh
ww run -join 127.0.0.1:4040
```

joins it. The host runs the world; each player's own fox moves at once,
predicted on their machine, and everyone else's comes from the host.
Each player keeps their own clock and coins: gameplay runs on each
player's game, while the level's crates are shared, pushed by everyone.

A game can also run on a machine of its own with no window:

```sh
ww serve
```

runs the dedicated server, which players join the same way.
[Playing together](multiplayer.md) covers directories, where players find
a game by name, and worlds split across servers by region.

## Ship it

```sh
ww package
```

cooks the models, builds the game and its server for release, and zips
them into `dist/hop-0.1.0-OS-ARCH.zip` with everything they need: the
physics library, the engine's font, the scenes, the cooked models and
every licence notice. Unzipped anywhere, it runs on a machine with nothing
installed but a Vulkan driver. Each system packages its own, so build it
on macOS, Linux and Windows to hand it out on all three.
[Packaging](packaging.md) has the details.
