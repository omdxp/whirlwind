<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.hotlib

Game code that is swapped while the game runs. A `[[shared]]` target
builds it into fun-out/lib/; this loads it, and when it is rebuilt,
loads the new one in its place. The game keeps its state in memory it
owns and hands it to the library's functions, so nothing is lost when
the code changes underneath.

Each load opens a copy under fun-out/hot/, never the built file itself:
Windows won't let the build replace a library that's open, and other
systems may hand back the one already loaded for the same path. A
rebuild is loaded once the file has stopped changing, so a library the
compiler is still writing is never opened.

## HotLibrary

```fun
pub compound HotLibrary {
  // The library as the build writes it.
  str       built;
  Library   lib;
  flag      loaded;
  // The copy that is open, deleted once a newer one replaces it.
  str       copy;
  // Loads so far; each copy is named after its own.
  num       generation;
  FileWatch watch;
  // A rebuild was seen and is waiting for the file to settle.
  flag      pending;
  // Why the last load failed, or "".
  str       error;
}
```

### HotLibrary.load

```fun
pub load() str
```

Loads the library as it is now, in place of the one loaded before,
which stays when this one can't be opened. Why it failed, or "".

### HotLibrary.reload_if_changed

```fun
pub reload_if_changed(f64 now) flag
```

Loads a rebuild once it has settled; true when new code was loaded.
`now` is any clock in seconds that only moves forward.

### HotLibrary.symbol

```fun
pub symbol(str name) Option<raw*>
```

The address of the function `name` exports, or none.

### HotLibrary.free

```fun
pub free()
```

## hot_library

```fun
pub fun hot_library(str name) HotLibrary
```

The `[[shared]]` library named `name`, not loaded yet.
