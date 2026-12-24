# Whirlwind

A 2D and 3D game engine written in [Fun](https://github.com/omdxp/fun),
aiming at photoreal open worlds played together: GPU-driven rendering,
virtualized geometry that streams in only the triangles a frame can show,
ray-traced light where the GPU has it, physics, animation, networking,
cities grown from a seed, and an editor. Games are written in Fun too, on
the engine's game runtime, and packaged for macOS, Linux and Windows.

## Building

```sh
bash scripts/fetch-glfw.sh
bash scripts/fetch-jolt.sh
bash scripts/fetch-wamr.sh
bash scripts/fetch-assets.sh
fun build
./fun-out/bin/ww world
```

[Building](docs/building.md) says what to install on each system.

## Making a game

```sh
ww new hop
cd hop
ww run
```

makes a small game and plays it. The [tutorial](docs/tutorial.md) takes it
from there to a game played together and packaged, and
[mods](docs/mods.md), Fun compiled to WebAssembly, play along in a sandbox.

## Documentation

[docs/](docs/README.md) has a guide for each part of the engine and a
[tour of the `ww` scenes](docs/tour.md) that show them, and the [API
reference](docs/api/index.md) lists every public item of every module.

## License

MIT, see [LICENSE](LICENSE). The models, typeface and other works by
others in the repository, and the libraries the build downloads, keep
their own licenses, listed with their credits in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
