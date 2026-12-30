# Mods

A mod is Fun compiled to WebAssembly that plays along with a game. Each
runs in a sandbox of its own: it can't open files, sockets or anything
else outside its own memory, it reaches the game only through the
functions the game offers it, and a mod that fails, or runs too long,
stops alone while the game plays on.

## Making one

A mod is a Fun package with a `[[wasm]]` target, depending on the
engine's `modapi` package:

```toml
[package]
name = "beacon"
version = "0.1.0"

[deps]
wwmod = { path = "/path/to/whirlwind/modapi" }

[[wasm]]
name = "beacon"
path = "src/beacon.fn"
```

It exports any of three functions, which the game calls:

- `start()` once, when the game is set up;
- `step(f32 dt)` on every fixed step, `dt` seconds long;
- `draw()` on every frame.

and calls the game through what `modapi/src/ww.fn` declares:

| Function | What it does |
| --- | --- |
| `ww_note(line)` | shows `line` under the game's title this frame |
| `ww_log(line)` | writes `line` to the game's log, naming the mod |
| `ww_time()` | seconds since the game started |
| `ww_player_x()`, `_y()`, `_z()` | where the player's feet are |
| `ww_near(x, y, z, radius)` | whether the player is within `radius` metres |
| `ww_draw_box(x, y, z, sx, sy, sz, yaw, r, g, b)` | draws a box this frame, from `draw` only |

```fun
use deps.wwmod.src.ww;

pub fun start() {
  ww_log("hello");
}

pub fun draw() {
  ww_draw_box(ww_player_x(), ww_player_y() + 2.5, ww_player_z(), 0.4, 0.4, 0.4, 0, 1, 0.75, 0.2);
}
```

`fun build` compiles it with [wasi-sdk](building.md), found through
`WASI_SDK_PATH`, into `fun-out/lib/NAME.wasm`.

## In a game

Put each mod's package in a folder under the game's `mods/`. `ww run`
builds them along with the game and copies their modules into
`fun-out/bin/mods`, and the game loads every module in a `mods` folder
beside it. `ww package` ships them the same way, with WAMR's library
beside the game. `-mods A.wasm,B.wasm` loads more, files or folders of
them.

Mods run in each player's own game, so they suit what a player sees and
hears, not what players share: a dedicated server runs none.

## What a mod can't do

- Read or write files, read the environment or its arguments: it gets
  WebAssembly's system interface with none of them.
- Run for long: every call into a mod may run twenty million
  instructions, then the mod stops with "instruction limit exceeded".
- Reach the game's memory, or another mod's.

A mod that traps or runs too long logs why, shows "NAME stopped: why"
for as long as the game runs, and isn't called again.

## The samples

`mods/` holds two, which `ww mods` builds into `fun-out/mods`:

- `beacon` sets a box bobbing near where the player starts, notes how
  far away it is and logs when it's reached.
- `rogue` tries to read the scene's file, which it can't, then loops
  forever on its tenth step, which the game stops.

```sh
ww mods
ww walk -mods fun-out/mods
```

## In the engine

Mods sit behind the `Mods` port in `src/whirlwind/mods/mods.fn`, and games
offer them the `ModApi` shape. The adapter today is `WamrMods`, on
[WAMR](https://github.com/bytecodealliance/wasm-micro-runtime)'s
classic interpreter, loaded while the game runs and built by
`scripts/fetch-wamr.sh`. A new game function goes in four places: a
method on `ModApi`, the game's answer to it in `game.fn`, a native
registered in `mods_wamr.fn`, and its declaration in `modapi/src/ww.fn`.
