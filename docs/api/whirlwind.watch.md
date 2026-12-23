<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.watch

Notices when a file on disk is saved, so whatever was read from it (a
level, a shader, a config) can be read again while the game runs. It
looks at the file's modified time at most a few times a second; a file
that goes missing for a moment, as editors do while saving, is waited
out rather than reported.

## FileWatch

```fun
pub compound FileWatch {
  str path;
  // The modified time last seen, or -1 before the file was ever found.
  num stamp;
  // Seconds between looks at the disk.
  f64 every;
  // When to look next, on the caller's clock.
  f64 next;
}
```

### FileWatch.changed

```fun
pub changed(f64 now) flag
```

True once each time the file has been saved since it was last seen.
`now` is any clock in seconds that only moves forward.

## file_watch

```fun
pub fun file_watch(str path) FileWatch
```

A watch on `path`, taking its current state as already seen.
