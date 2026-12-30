<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.bindings

Keeps the controls a player chose with their settings, and gives them
back to the game's input the next time.

## save_bindings

```fun
pub fun save_bindings(Input* in, Settings* s)
```

Puts what's bound to every action `in` tells the player of into `s`.

## load_bindings

```fun
pub fun load_bindings(Input* in, Settings* s)
```

Binds what `s` has kept.
