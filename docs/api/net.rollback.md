<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.rollback

Rollback: every player runs the same deterministic simulation, one
frame at a time, from every player's inputs. Inputs from the others
arrive late, so a frame is first run on a guess (each player keeps
doing what they last did); when a real input turns out different, the
simulation goes back to the last frame it got right and plays forward
again with what really happened. Players see their own input at once
and everyone else's corrected within a round trip, and every machine
ends in exactly the same state. It suits small competitive games whose
whole state is cheap to save; the simulation itself must be
deterministic (no wall clock, no unseeded randomness, no floating point
that differs between machines).

The game hands over three closures: `save` writes the whole state,
`load` reads it back, and `step` runs one frame from every player's
input. Inputs are numbers, usually a bit per button.

## ROLLBACK_WINDOW

```fun
pub const num ROLLBACK_WINDOW = 64;
```

Frames of state and input remembered: how far back a correction can
reach.

## Rollback

```fun
pub compound Rollback {
  num                       players;
  num                       local;
  closure(ByteWriter*) void save;
  closure(ByteReader*) void load;
  closure(num*) void        step;
  // The next frame to run.
  num                       frame;
  // The earliest frame whose guessed input turned out wrong, or -1.
  num                       redo_from;
  Vec<FrameRecord>          ring;
  // Frames run again by corrections, all told.
  num                       replayed;
}
```

### Rollback.input

```fun
pub input(num player, num frame, num value)
```

Player `player`'s real input for `frame`, from this machine or the
network. One for a frame long gone or not yet near is ignored; one
that differs from the guess run marks that frame to be replayed.

### Rollback.advance

```fun
pub advance(num local_input)
```

Runs the next frame, after replaying any frames corrected since the
last one. `local_input` is this machine's player's input for it.

### Rollback.free

```fun
pub free()
```

## rollback_new

```fun
pub fun rollback_new(
  num                       players,
  num                       local,
  closure(ByteWriter*) void save,
  closure(ByteReader*) void load,
  closure(num*) void        step
) Rollback
```

Rollback for `players` players, this machine being player `local`.
