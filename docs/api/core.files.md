<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.files

Finding the files a program ships with: its fonts, models, scenes and
shared libraries. A packaged game keeps them beside its executable, and
a game run from its project, or the engine from its checkout, keeps them
under the directory it runs in, so both places are looked in, in that
order, under the same relative path; then the engine's own files, for a
tool of the engine's run from a game's directory. A program whose files are
all in some other folder has that looked in first.

## exe_dir

```fun
pub fun exe_dir() str
```

The directory the running executable is in, or "" when the system can't
say.

## REPOSITORY

```fun
pub const str REPOSITORY = "https://github.com/omdxp/whirlwind";
```

The engine's repository.

## look_in_engine

```fun
pub fun look_in_engine(str root)
```

Has `shipped_file` look in `root`, the engine's checkout, after the
places a program's own files are.

## look_first_in

```fun
pub fun look_first_in(str dir)
```

Has `shipped_file` look in `dir` before everywhere else, "" for nowhere.

## shipped_file

```fun
pub fun shipped_file(str rel) str
```

Where the file at `rel`, a path relative to wherever the program's files
are, is: in the folder to look in first when there's one and it's there,
else beside the executable if it's there, else `rel` itself from the
working directory if it's there, else under the engine's checkout when
one was given; `rel` when it's nowhere.

## how_to_fetch

```fun
pub fun how_to_fetch(str script) str
```

What to do for files `script`, one of the engine's under scripts/,
fetches: run it, in the engine's repository where this isn't that.

## kept_out

```fun
pub fun kept_out() str
```

Why the program can't read the files it ships with, or "". macOS keeps
programs out of Downloads, Desktop and Documents until they're let in,
and what's there then looks missing, the program's own file too.

## player_dir

```fun
pub fun player_dir(str game) str
```

Where the player's own files of a game called `game` go, as their
settings: where each system keeps programs' own for the user, or beside
the program where it won't say.

## library_file

```fun
pub fun library_file(str vendor, str windows, str macos, str linux) str
```

Where a library scripts/fetch-NAME.sh puts in vendor/`vendor` is, from the
engine's own directory: by its Windows, macOS or Linux name.

## library_places

```fun
pub fun library_places(str rel) Vec<str>
```

The places a library that's `rel` in the engine may be: beside the
program, as a packaged game ships it, then the engine's own, then wherever
the system looks.

## library_open_shipped

```fun
pub fun library_open_shipped(str rel) Result<Library, str>
```

Opens the library that's `rel` in the engine, from the first place it is.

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
