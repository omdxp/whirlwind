<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.files

Finding the files a program ships with: its fonts, models, scenes and
shared libraries. A packaged game keeps them beside its executable, and
a game run from its project, or the engine from its checkout, keeps them
under the directory it runs in, so both places are looked in, in that
order, under the same relative path; then the engine's own files, for a
tool of the engine's run from a game's directory.

## exe_dir

```fun
pub fun exe_dir() str
```

The directory the running executable is in, or "" when the system can't
say.

## look_in_engine

```fun
pub fun look_in_engine(str root)
```

Has `shipped_file` look in `root`, the engine's checkout, after the
places a program's own files are.

## shipped_file

```fun
pub fun shipped_file(str rel) str
```

Where the file at `rel`, a path relative to wherever the program's files
are, is: beside the executable if it's there, else `rel` itself from the
working directory if it's there, else under the engine's checkout when
one was given; `rel` when it's nowhere.

## cooked_file

```fun
pub fun cooked_file(str rel) str
```

Where `ww cook` puts the cooked form of the source model at `rel`: the
same path under `cooked/` in place of `assets/`, ending `.wwm`.

## model_file

```fun
pub fun model_file(str rel) str
```

The model to load for the source model at `rel`: its cooked form when
it ships, as a packaged game has only that, else the source itself.
