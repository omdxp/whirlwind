# Whirlwind documentation

Whirlwind is a 2D and 3D game engine written in
[Fun](https://github.com/omdxp/fun). These guides cover building it,
making a game with it, and each of its systems; the API reference lists
every public item of every module, from its doc comments.

## Start here

- [Building](building.md): what to install on macOS, Linux and Windows,
  and the scripts that fetch the libraries and sample assets.
- [Tutorial](tutorial.md): a game start to finish, from `ww new` to a
  package, played together on the way. CI builds it on every change.
- [A tour of the scenes](tour.md): the `ww` commands that show each part
  of the engine, and their options.

## Making games

- [Games](games.md): a game as a Fun package on the engine's runtime,
  its gameplay, and `ww run`.
- [Scenes and the editor](scenes.md): everything a scene file holds, and
  editing one in `ww edit`.
- [Playing together](multiplayer.md): hosting, joining, dedicated servers,
  directories, and a world shared by a server for each region.
- [Mods](mods.md): Fun compiled to WebAssembly, played along with a game
  in a sandbox of its own.
- [Packaging](packaging.md): a game zipped with all it needs to run.
- [Profiling](profiling.md): where a frame's time goes, on the CPU, the
  GPU and the network.
- [Recording](recording.md): a scene or a game as a movie, a GIF or
  frames, at any size.

## The engine

- [How the engine is built](engine.md): its layers, ports and adapters,
  and a map of its modules.
- [Rendering](rendering.md): the 3D renderer, the paths it takes on
  different GPUs, light, sky, weather, the camera and the path-traced
  reference.
- [Models and scans](models.md): glTF models, cooking, and detailed
  models and photogrammetry scans drawn through virtualized geometry.
- [Physics](physics.md): rigid bodies, characters, cars and destruction.
- [Animation](animation.md): skeletal animation, motion matching and
  faces.
- [Worlds](worlds.md): streamed open worlds, cities grown from a seed,
  traffic and crowds.
- [API reference](api/index.md): written by `fun doc` from the source.
