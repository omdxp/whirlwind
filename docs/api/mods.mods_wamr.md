<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# mods.mods_wamr

`Mods` on WAMR, the WebAssembly Micro Runtime, loaded while the program
runs. scripts/fetch-wamr.sh builds the library into vendor/wamr. Each
mod gets WASI with no folders, no environment and no arguments, so it
can write to the game's output and nothing else, and every call into a
mod may run only so many instructions.

## WamrMods

```fun
pub compound WamrMods {
  Vec<WamrMod> mods;
  // While a mod is called: the game it may ask, and which mod it is.
  ModApi       api;
  num          calling;
}
```

Loaded mods keep this compound's address, so it stays where it is
until it's closed.

### WamrMods.close

```fun
pub close()
```

Unloads every mod.

### WamrMods.load

```fun
pub load(str path) str
```

### WamrMods.count

```fun
pub count() num
```

### WamrMods.name

```fun
pub name(num i) str
```

### WamrMods.failure

```fun
pub failure(num i) str
```

### WamrMods.start

```fun
pub start(ModApi api)
```

### WamrMods.step

```fun
pub step(ModApi api, f32 dt)
```

### WamrMods.draw

```fun
pub draw(ModApi api)
```

## wamr_library

```fun
pub fun wamr_library() str
```

Where WAMR is, from the engine's own directory.

## wamr_mods

```fun
pub fun wamr_mods() WamrMods
```

No mods loaded yet.
