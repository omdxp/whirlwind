# Third-party notices

Whirlwind's own code is under the MIT License in `LICENSE`. These are the
works by others that the repository includes or builds against, and their
terms.

## Included in this repository

### glTF sample models

`assets/models/` holds models from the Khronos Group's
[glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets),
each with its own `LICENSE.md` as published there. The four Lantern
textures and the Sheen Cloth's buffer and textures are downloaded by
`scripts/fetch-assets.sh` from the same repository rather than kept here.
The Lamp is the Lantern with its textures made 512 pixels across. The
models' metadata files, the `LICENSE.md` files among them, are © The
Khronos Group Inc., under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode).

The credits are as the Khronos Group's repository gives them.

| Model | Credit | License |
|---|---|---|
| Box Vertex Colors | Marco Hutter, 2023 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Fox | Model by PixelMannen, 2014 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| | Rigging and animation © 2014 tomkranis | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) |
| | glTF conversion © 2017 @AsoboStudio and @scurest | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) |
| Lantern | © 2017 Microsoft, by sbtron; Draco compression of the upstream version © 2018 Frank Galligan | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Metal-Rough Spheres (textureless) | Krill Gavrilov, 2019, generated with Open CASCADE Technology | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Sheen Cloth | © 2020 Microsoft | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Simple Meshes | Marco Hutter, 2017 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Simple Skin | Marco Hutter, 2017 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |
| Texture Coordinate Test | © 2017 Analytical Graphics, Inc., by Ed Mackey | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode) |

The Fox is used unchanged, from
[Models/Fox](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/e124e8d8d7330a5372bc2b4d00d39a4a9d7997ea/Models/Fox).

### Lee Perry-Smith's head

`scripts/fetch-assets.sh` downloads "Infinite, 3D Head Scan" by Lee
Perry-Smith, Infinite-Realities, based on a work at www.triplegangers.com,
unchanged, from
[the three.js examples](https://github.com/mrdoob/three.js/tree/4500a366ccfd5a59aa2ed296c386fa42bb4edb8c/examples/models/gltf/LeePerrySmith).
It is licensed under the
[Creative Commons Attribution 3.0 Unported License](https://creativecommons.org/licenses/by/3.0/legalcode),
as `assets/models/lee-perry-smith/LICENSE.md` says.

### The face

`assets/models/face/Face.glb` is a scanned face, its 52 expression shapes
and a captured performance, from Filmic Worlds' "Solving Face Scans for
ARKit" data (scan talent Colin Zargarpour, cleanup by Centaur Digital,
the performance captured with Bannaflak's Face Cap), converted from FBX by
`scripts/convert-face.py`, under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

### 100STYLE

`scripts/fetch-assets.sh` downloads the Neutral style of "The 100STYLE
Dataset - Ian Mason" (https://www.ianxmason.com/100style/), unchanged,
from a copy kept as Whirlwind's `sample-assets-1` release, under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode),
as `assets/mocap/100style/LICENSE.md` says.

### Carnegie Mellon University motion capture

`scripts/fetch-assets.sh` downloads takes of the
[Carnegie Mellon University Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu),
free for use in research and commercial projects worldwide, as
`assets/mocap/cmu/LICENSE.md` says. The data used in this project was
obtained from mocap.cs.cmu.edu. The database was created with funding
from NSF EIA-0196217.

### ambientCG surfaces

`scripts/fetch-assets.sh` downloads the colour, normal and roughness maps
of five surfaces from [ambientCG](https://ambientcg.com): Bricks076C,
Concrete034, Plaster001, Asphalt026C and PavingStones138, by Lennart
Demes, under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

### Coast Rocks 05

`assets/models/coast-rocks/` holds the glTF of
[Coast Rocks 05](https://polyhaven.com/a/coast_rocks_05), a photogrammetry
scan by Rob Tuytel, from Poly Haven, and `scripts/fetch-assets.sh`
downloads its buffer and 2K textures, unchanged, from Poly Haven, under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

### Atkinson Hyperlegible

`assets/fonts/atkinson/` holds the Atkinson Hyperlegible typeface, which
tests read, Copyright 2020 Braille Institute of America, Inc., under the
SIL Open Font License 1.1, whose full text is in
`assets/fonts/atkinson/OFL.txt`.

### font8x8

The bitmap glyphs in `src/whirlwind/text/font8x8.fn` are from Daniel Hepper's
[font8x8](https://github.com/dhepper/font8x8), in the public domain, based
on IBM's public domain VGA fonts.

### Jolt Physics bindings

`src/whirlwind/physics/jolt.fn` is generated by `fun bindgen` from `joltc.h`, the C
interface to Jolt Physics, MIT License, Copyright (c) Amer Koleci and
Contributors.

### WAMR bindings

`src/whirlwind/mods/wamr.fn` is generated by `fun bindgen` from WAMR's
`wasm_export.h` and `lib_export.h`, the Apache License 2.0 with LLVM
Exceptions, Copyright (C) 2019 Intel Corporation.

### OpenSSL

What's built on macOS has [OpenSSL](https://openssl-library.org) 3 in it, from
Homebrew, which encrypts games on a network: the Apache License 2.0, kept in
`src/whirlwind/net/LICENSE.openssl`, Copyright (c) 1998-2026 The OpenSSL
Project Authors. Linux uses the system's, and Windows its own.

## Downloaded when building

These aren't kept in the repository; the scripts named fetch them, and
copy each one's license next to it under `vendor/`.

- [GLFW](https://www.glfw.org/) 3.5.1, by `scripts/fetch-glfw.sh`: the
  zlib/libpng License, Copyright (c) 2002-2006 Marcus Geelnard and
  Copyright (c) 2006-2019 Camilla Löwy.
- [SDL](https://www.libsdl.org/) 3.4.22, for gamepads, by
  `scripts/fetch-sdl.sh`: the zlib License, Copyright (C) 1997-2026 Sam
  Lantinga.
- [joltc](https://github.com/amerkoleci/joltc), by `scripts/fetch-jolt.sh`:
  the MIT License, Copyright (c) Amer Koleci and Contributors; and the
  [Jolt Physics](https://github.com/jrouwe/JoltPhysics) release it builds,
  the MIT License, Copyright 2021 Jorrit Rouwe.
- [WAMR](https://github.com/bytecodealliance/wasm-micro-runtime) 2.4.6,
  the WebAssembly Micro Runtime that runs mods, by `scripts/fetch-wamr.sh`:
  the Apache License 2.0 with LLVM Exceptions, Copyright (C) 2019 Intel
  Corporation.
- [MoltenVK](https://github.com/KhronosGroup/MoltenVK) 1.4.2, which draws
  Vulkan with Metal on macOS, by `scripts/fetch-moltenvk.sh`: the Apache
  License 2.0, Copyright (c) 2015-2026 The Brenwill Workshop Ltd.
- [AMD FidelityFX SDK](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK)
  1.1.4, for FidelityFX Super Resolution 3.1, by `scripts/fetch-fsr.sh`:
  the MIT License, Copyright (C) 2024 Advanced Micro Devices, Inc.
- [OpenAL Soft](https://openal-soft.org) 1.25.2, which plays sound on
  Windows, by `scripts/fetch-openal.sh`: the GNU Library General Public
  License 2, loaded as the separate, replaceable `soft_oal.dll`, its source
  at [kcat/openal-soft](https://github.com/kcat/openal-soft/tree/1.25.2),
  with PFFFT, under the license beside it.
- [wasi-sdk](https://github.com/WebAssembly/wasi-sdk) 35, which compiles
  mods to WebAssembly, by `scripts/fetch-wasi-sdk.sh`: the Apache License
  2.0 with LLVM Exceptions. A mod's module carries the parts of
  wasi-sdk's C library, wasi-libc, that the mod uses, under wasi-libc's
  own licenses.

## Downloaded by the valley's Blender scripts

The scripts under `scripts/blender` download these into `fun-out` as they
build the valley's models and sounds; none is kept in the repository.

- Street lamps, benches, bins, utility boxes, hydrants and air
  conditioners from [Poly Haven](https://polyhaven.com), CC0.
- The people's bodies, through the MPFB extension, their skin, clothes
  and hair from the MakeHuman system assets, CC0, and the MakeHuman
  community's asset packs, CC0 and CC BY 4.0, whose authors
  `assets/makehuman/LICENSE.md` names.
- The land's ground and rock from Poly Haven, CC0: Ganges River Pebbles,
  Brown Mud Rocks 01, Mud Forest and Cliff Side.
- The mountains' and the valley's heights, and their colours from above:
  swissALTI3D and SWISSIMAGE of the Reuss valley and Lake Uri, Source:
  Federal Office of Topography swisstopo, brought to the trailer's scale and
  its river moved.
- The town's walls, roofs, roads and paving from Poly Haven, CC0: Asphalt
  02, Asphalt Pit Lane, Blue Plaster Weathered, Castle Brick 07, Clay Roof
  Tiles 03, Cobblestone 01, Cobblestone Pavement, Cobblestone Square,
  Concrete Pavement, Concrete Wall 007, Cracked Concrete, Grey Plaster 02,
  Painted Plaster Wall, Pavement 02, Red Plaster Weathered, Roof 07,
  Weathered Brown Planks, White Plaster Rough 01, Worn Mossy Plasterwall
  and Yellow Plaster.
- The quay's stone and the boats' and piles' wood from Poly Haven, CC0:
  Large Sandstone Blocks 01, Wood Peeling Paint Weathered, Wood Table Worn
  and Rough Wood.
- Bark, leaves and the town's surfaces from
  [ambientCG](https://ambientcg.com), CC0.
- The sounds `scripts/blender/sounds.py` makes, each checked against its
  SHA-256, all CC0 but for the leaves in the rain and the music:
  - wind: [wind1](https://opengameart.org/content/wind1) by Luke.RUSTLTD;
  - people talking, the market, birds, a church bell, a fountain, rain,
    thunder, splashes and the river from inside it: recordings by Joseph Sardin from
    [BigSoundBank](https://bigsoundbank.com), each by its number there in
    the script;
  - rain on leaves: [Rain on leaves](https://commons.wikimedia.org/wiki/File:Rain_on_leaves_(Gravity_Sound).wav)
    by Gravity Sound, from Wikimedia Commons, under
    [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), looped and
    its lowest frequencies taken away;
  - the river: [stream-river-water-up-close](https://commons.wikimedia.org/wiki/File:433589_jackthemurray_stream-river-water-up-close.wav)
    by jackthemurray, from Wikimedia Commons;
  - road noise: [Car 1](https://opengameart.org/content/car-1-1) by
    Yaroslav Novikov;
  - the engine, horn and door: [Car Sound Effects Pack](https://opengameart.org/content/car-sound-effects-pack-low-quality)
    by GGBotNet;
  - footsteps: [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone)
    by Fantozzi;
  - the trailer's music: "keep you heart close to your chest." from
    [PEACE is king here.](https://opengameart.org/content/peace-is-king-here)
    by bbatv, under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/),
    and under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) at
    [bbatv's own page](https://bbatv.bandcamp.com/track/keep-your-heart-close-to-your-chest),
    cut to the trailer's length;
  - the trailer's other scores: "Whispering Wind", "Nottoway Park" and
    "Through the Leaves" from
    [Sweater Weather](https://opengameart.org/content/sweater-weather-%E2%80%94-17-calming-solo-acoustic-guitar-tracks)
    by [Matthew C. Wright](https://matthewcwright.com/album/sweater-weather/),
    under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), cut to
    the trailer's length, an echo and a swell laid under them.
