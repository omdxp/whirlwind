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
  [mods](mods.md), and on Windows the Visual C++ runtime they were built
  against, OpenAL Soft for its sound, and FSR when the engine has it;
- the game's mods, built, in `mods/`;
- the engine's font, the game's scenes, its cooked models and its
  [icon](games.md#the-icon), which on Windows is put into the programs too;
- the libraries' licences and every licence notice under `assets/`, in
  `licences/`;
- a short README saying how to play it, host it and serve it.

Unzipped anywhere, it runs on a machine with nothing installed but a
Vulkan driver, wherever it's started from: the game finds its files
beside its executable first, then where it runs.

On Windows the game opens no console beside its window; its server keeps
one. Why a game couldn't start is said in a box over the desktop.

Each system packages its own, so build the package on macOS, Linux and
Windows to hand it out on all three. CI packages the
[tutorial's](tutorial.md) game on all three, unzips it with the system's
own tools, runs its server from the package and joins it from a
directory with nothing of the project's in it.
