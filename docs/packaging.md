# Packaging

```sh
ww package
```

In a game's directory, `ww package` ships the game. It cooks the models,
builds the game and its dedicated server for release, and zips them into
`dist/NAME-VERSION-OS-ARCH.zip` (`-out DIR` for another directory), one
folder holding:

- the game and its server, `NAME` and `NAME_server`;
- Jolt's library beside them, WAMR's too when the game has
  [mods](mods.md), on macOS MoltenVK, which draws Vulkan with Metal, and on
  Windows the Visual C++ runtime they were built against, OpenAL Soft for
  its sound, and FSR when the engine has it;
- the game's mods, built, in `mods/`;
- the engine's font, the game's scenes, its cooked models and its
  [icon](games.md#the-icon), which on Windows is put into the programs too;
- the libraries' licences and every licence notice under `assets/`, in
  `licences/`;
- a short README saying how to play it, host it and serve it.

Unzipped anywhere, it runs on a machine with nothing installed but, on
Linux and Windows, a Vulkan driver, wherever it's started from: the game finds its files
beside its executable first, then where it runs.

macOS holds back a downloaded game that Apple hasn't checked. Until yours is
signed and notarized, its players let it start from Terminal with
`xattr -dr com.apple.quarantine` and the game's folder. They also move it
out of Downloads, where macOS may not let a game read its own files.

On macOS a game runs on the version it's built on and later ones. For older
ones too, back to macOS 12, set `MACOSX_DEPLOYMENT_TARGET=12.0` when you
package it.

On Windows the game opens no console beside its window; its server keeps
one. Why a game couldn't start is said in a box over the desktop.

Each system packages its own, so build the package on macOS, Linux and
Windows to hand it out on all three. CI packages the
[tutorial's](tutorial.md) game on all three, unzips it with the system's
own tools, runs its server from the package and joins it from a
directory with nothing of the project's in it.

## Whirlwind itself

`ww release`, in this repository, zips the engine's own tool as
`whirlwind-VERSION-OS-ARCH.zip`: `ww`, the libraries it loads, the scenes
it opens with nothing fetched and the models they and a new game need.
What's too large for it, as the city and the characters, says how to get
it from the repository. With `-valley DIR` it zips the valley to play
too, as `whirlwind-valley-VERSION-OS-ARCH.zip`, from where
`ww valley -pack DIR` put its models, pictures and sounds;
`scripts/fetch-valley.sh` downloads them ready packed.

Publishing a release on GitHub, tagged `v` and the version in `fun.toml`,
runs `.github/workflows/release.yml`: it builds and zips on each system,
unzips what it made somewhere else and tries it
(`scripts/check-release.sh`), then attaches it to the release.

`scripts/check-release.sh DIR` makes a game with the `ww` zipped in `DIR`,
builds it, plays it and packages it, and runs every command `ww help`
lists in an empty folder; a command it doesn't know fails it, so a new one
is added there too. A game made by a released `ww` uses the engine at the
version's tag. Before there's a release that tag may not exist, so the
check builds the game with the checkout's engine and says so;
`check-release.sh DIR tag` uses the tag, as the workflow does for a
published release. Every week `.github/workflows/released.yml` makes a
game with the latest published release and the latest Fun, which finds a
release a new Fun has stopped building.
