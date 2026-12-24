<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.project

Game projects: `ww new` makes one, `ww cook` cooks its models,
`ww run` builds and plays it, and `ww package` zips it up to ship. A project is a Fun package depending on
this engine, its scenes under scenes/, its source models under assets/
and their cooked forms under cooked/.

## engine_root

```fun
pub fun engine_root() str
```

Where the engine's checkout is: `WW_HOME` when set, else the one this
`ww` was built in, whose executable sits two directories down, in
fun-out/bin. "" when neither holds the engine.

## new_project

```fun
pub fun new_project(str name, str parent) str
```

Makes a new game called `name` in a directory of that name under
`parent`: a scene to play, the fox to play it as, and the code that
plays it. Why it couldn't, or "".

## cook_model

```fun
pub fun cook_model(str from, str to) Result<str, str>
```

Cooks the glTF model at `from` to `to`, a model as detailed as a scan
cut into virtual parts: what it holds, or why it couldn't.

## cook_project

```fun
pub fun cook_project() num
```

Cooks every glTF model under the project's assets/ that changed since it
was last cooked. How many it cooked, or -1 when one failed, said why.

## project_program

```fun
pub fun project_program(flag server) str
```

The project's game: its first program whose name doesn't end
`_server`, else its package's name; or, with `server`, its first program
whose name does. "" when there's no fun.toml here, or it names none.

## stage_engine_files

```fun
pub fun stage_engine_files(str root, str bin, flag mods) str
```

Puts the files every game needs from the engine at `root` beside a
program in `bin`: its font with the font's licence, under the same
paths, and its libraries, WAMR's only when the game has `mods`. Why it
couldn't, or "".

## build_mods

```fun
pub fun build_mods(str dir, str out, Vec<str>* made) str
```

Builds every mod in `dir`, a folder of Fun packages each with a
`[[wasm]]` target, with `fun build` in its own folder, and copies the
modules they make into `out`, adding each copy's path to `made`. Why
one couldn't be built, or "".

## package_project

```fun
pub fun package_project(str out_dir) num
```

`ww package`: the game in this directory cooked, built for release and
zipped, with everything it needs to run on a machine with nothing
installed, into `out_dir`/NAME-VERSION-OS-ARCH.zip. Its one folder holds
the game and its dedicated server; Jolt's library, WAMR's for a game
with mods, and on Windows the Visual C++ runtime, beside them; the
mods, built, under mods/; the engine's font; the scenes and cooked
models; the libraries' licences and every licence notice under assets/,
under licences/; and a short README. Its exit code.

## run_project

```fun
pub fun run_project(Vec<str>* args, flag server) num
```

`ww run`, or `ww serve` with `server`: cooks the project's models,
builds it with `fun build` and its mods under mods/, puts the engine's
files and the mods beside it, and runs the game, or its dedicated
server, with `args`. Its exit code.
