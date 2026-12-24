<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.mods

What game code runs mods through, whichever runtime runs underneath:
`WamrMods` on WAMR today. A mod is a WebAssembly module built from Fun
with a `[[wasm]]` target, exporting any of `start()`, `step(f32 dt)` and
`draw()`. It reaches the game only through `ModApi`, so it can't touch
files, sockets or memory outside its own, and a mod that fails stops
alone while the game plays on. mods_host picks the runtime at build
time.

## ModApi

```fun
pub shape ModApi {
  // Shows `line` under the title this frame.
  note(str line);
  // Writes `line` to the game's log as said by the mod `name`.
  log(str name, str line);
  // Seconds since the game started.
  time() f64;
  // Where the player's feet are.
  player_position() Vec3;
  // Whether the player is within `radius` metres of `at`.
  near(Vec3 at, f32 radius) flag;
  // Draws a box `size` across at `at`, turned `yaw` radians about up, in
  // `color`, this frame.
  draw_box(Vec3 at, Vec3 size, f32 yaw, Vec3 color);
}
```

What a mod may ask of the game, which the game implements. A mod calls
it through the functions modapi/src/ww.fn declares.

## Mods

```fun
pub shape Mods {
  // Loads the mod at `path`, a `.wasm` file. Why it couldn't, or "".
  load(str path) str;
  // How many mods are loaded, stopped ones included.
  count() num;
  // Mod `i`'s name: its file's name without `.wasm`.
  name(num i) str;
  // Why mod `i` stopped, or "" while it runs.
  failure(num i) str;
  // Calls `start` on every running mod exporting it, once the game is
  // set up.
  start(ModApi api);
  // Calls `step` on every running mod exporting it, each fixed step of
  // `dt` seconds.
  step(ModApi api, f32 dt);
  // Calls `draw` on every running mod exporting it, each frame.
  draw(ModApi api);
}
```

Mods loaded into a game, each with its own memory.
