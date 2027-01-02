<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.shared_files

Files read a piece at a time, from any thread, for as long as the game
runs: one of each path however many read it, and only so many of them open
with the system at once. A system lets a program have only so many files
open, macOS 256 of them where a game is started from the desktop, and a
world's models are more than that in parts. One that had to be closed is
opened again when it's next read.

## SharedFile

```fun
pub compound SharedFile {
  str  path;
  File file;
  // How many opened it and haven't closed it, and how many are reading it
  // now.
  num  users;
  num  reading;
  // When it was last read, in reads of any.
  num  last;
}
```

### SharedFile.read_at

```fun
pub read_at(num offset, u8* into, num length) num
```

Reads up to `length` bytes `offset` bytes into it: how many were read,
fewer than `length` only at its end, or -1. Threads may read at once.

### SharedFile.close

```fun
pub close()
```

One who opened it is done with it, and the last lets go of it.

## shared_file

```fun
pub fun shared_file(str path) SharedFile*
```

The file at `path`, to read until it's closed, or nil when it can't be
opened.
