<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.autosave

A game kept as it's played, for the next time to go on from: numbers by
name in a file of the player's own, written every so often and whenever
the game says. What was kept before stays whole until the new is.

## Autosave

```fun
pub compound Autosave {
  str             path;
  Vec<KeptNumber> all;
  // How often it's due, in seconds, and how long since it last was.
  f32             every;
  f32             since;
  // Whether anything differs from what's in the file.
  flag            changed;
}
```

### Autosave.has

```fun
pub has(str id) flag
```

Whether `id` was kept.

### Autosave.number

```fun
pub number(str id, f32 usual) f32
```

What was kept as `id`, or `usual`.

### Autosave.put

```fun
pub put(str id, f32 value)
```

Has `id` be `value` from the next `save` on.

### Autosave.drop

```fun
pub drop(str id)
```

Forgets `id`.

### Autosave.due

```fun
pub due(f32 dt) flag
```

Counts `dt` seconds more played; whether it's time to `put` how things
are and `save` them.

### Autosave.load

```fun
pub load() flag
```

Reads what was kept. Whether anything was.

### Autosave.save

```fun
pub save() str
```

Keeps it all, if any of it changed. Why it couldn't, or "".

### Autosave.free

```fun
pub free()
```

## autosave

```fun
pub fun autosave(str game, f32 every = 30) Autosave
```

What `game` keeps in its player's folder, due every `every` seconds.
