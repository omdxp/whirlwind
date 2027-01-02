<div align="center">
  <img src="docs/whirlwind.png" alt="Whirlwind" width="220" />
  <h1>Whirlwind</h1>
  <p>A 2D and 3D game engine written in <a href="https://github.com/omdxp/fun">Fun</a>.</p>
  <p>
    <a href="docs/tutorial.md"><strong>Tutorial</strong></a>
    ·
    <a href="docs/README.md"><strong>Guides</strong></a>
    ·
    <a href="docs/tour.md"><strong>Tour</strong></a>
    ·
    <a href="docs/api/index.md"><strong>API</strong></a>
  </p>
</div>

It aims at photoreal open worlds played together: GPU-driven rendering,
virtualized geometry that streams in only the triangles a frame can show,
ray-traced light where the GPU has it, physics, animation, networking,
cities grown from a seed, and an editor. Games are written in Fun too, on
the engine's game runtime, and packaged for macOS, Linux and Windows.

## Building

```sh
bash scripts/fetch-glfw.sh
bash scripts/fetch-sdl.sh
bash scripts/fetch-jolt.sh
bash scripts/fetch-wamr.sh
bash scripts/fetch-moltenvk.sh
bash scripts/fetch-fsr.sh
bash scripts/fetch-openal.sh
bash scripts/fetch-assets.sh
fun build
./fun-out/bin/ww world
```

[Building](docs/building.md) says what to install on each system, and how
to play [the valley](docs/building.md#the-valley), a 1.37 GB download.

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

## The emblem

Lorenz's attractor, seen from the side its wings make a W: a butterfly
drawn as one line, whose wingbeat stirs up all that follows. The engine
[draws it itself](src/ww/lorenz.fn).
