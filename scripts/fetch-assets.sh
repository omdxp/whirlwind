#!/usr/bin/env bash
# Downloads the sample model files too large to keep in the repository,
# from pinned commits, and checks each against its SHA-256: textures and
# buffers from the Khronos glTF Sample Assets, which are CC0, Lee
# Perry-Smith's scanned head from the three.js examples, which is CC BY
# 3.0, ambientCG's CC0 surface textures, Poly Haven's CC0 scan of a
# coastal boulder, the neutral style of Ian Mason's 100STYLE motion
# capture, which is CC BY 4.0, and takes of Carnegie Mellon University's
# motion capture database, free for any use. Each asset's
# LICENSE.md, and THIRD_PARTY_NOTICES.md, say whose they are. Run from the repository
# root; safe to run again.
set -euo pipefail

COMMIT="e124e8d8d7330a5372bc2b4d00d39a4a9d7997ea"
BASE="https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/${COMMIT}/Models"

sha256() {
  if command -v sha256sum >/dev/null; then
    sha256sum "$1" | cut -d' ' -f1
  else
    shasum -a 256 "$1" | cut -d' ' -f1
  fi
}

fetch() {
  fetch_from "$BASE/$1" "$2" "$3"
}

fetch_from() {
  local url="$1" dest="$2" want="$3"
  if [ -f "$dest" ] && [ "$(sha256 "$dest")" = "$want" ]; then
    return
  fi
  echo "downloading $url"
  # A server that doesn't answer is tried again before giving up.
  curl -fsSL --connect-timeout 30 --retry 4 --retry-all-errors "$url" -o "$dest.part"
  if [ "$(sha256 "$dest.part")" != "$want" ]; then
    rm -f "$dest.part"
    echo "fetch-assets: $url doesn't match its checksum" >&2
    exit 1
  fi
  mv "$dest.part" "$dest"
}

# Unpacks zip archive $1 into directory $2.
unpack() {
  if command -v unzip >/dev/null; then
    unzip -q -o "$1" -d "$2"
  else
    # Git for Windows has no unzip, but Windows ships a tar that reads zips.
    "$SYSTEMROOT/System32/tar.exe" -xf "$1" -C "$2"
  fi
}

L="assets/models/lantern"
fetch Lantern/glTF/Lantern_baseColor.png "$L/Lantern_baseColor.png" a2d6aa660f0b9ce46b3863e955248454e73be96063218b799af9f750e0f7be71
fetch Lantern/glTF/Lantern_emissive.png "$L/Lantern_emissive.png" eafa6390501d537f5bbcf92c64ad1c39d2493aef4508e9cc9d537771efe8bad7
fetch Lantern/glTF/Lantern_normal.png "$L/Lantern_normal.png" 3318a4d3bef8be53c192d87b7401145493774126c54a22e50e1269f9476065fa
fetch Lantern/glTF/Lantern_roughnessMetallic.png "$L/Lantern_roughnessMetallic.png" 01b8105756fd86f13e66602f85ee03e7e5daf22a8531f32bef8bbe678cf38cf6
C="assets/models/sheen-cloth"
fetch SheenCloth/glTF/SheenCloth.bin "$C/SheenCloth.bin" 4ed1f49797ce52b9f653b8650a31fa249fac99524303b0e153804365fb7e45b1
fetch SheenCloth/glTF/SheenCloth_AO.jpg "$C/SheenCloth_AO.jpg" 5b40abcf27c3c8a3ccf16e4672da35a1b27680c4037c1b27f390398aaaa896ff
fetch SheenCloth/glTF/technicalFabricSmall_basecolor_256.png "$C/technicalFabricSmall_basecolor_256.png" e945c0b2aa6e3987d8bb8af23aca58a3f75cce2992bb4803bec8cac6cde8474e
fetch SheenCloth/glTF/technicalFabricSmall_normal_256.png "$C/technicalFabricSmall_normal_256.png" 299b1ccf8957d451d7841672b1750b5cfcea65fee1c97eec6b086dc3fdeea838
fetch SheenCloth/glTF/technicalFabricSmall_orm_256.png "$C/technicalFabricSmall_orm_256.png" 41c04abdb9531d00a4ac832d41f02cd549c7be74886c4d492475cfb95d239a20
fetch SheenCloth/glTF/technicalFabricSmall_sheen_256.png "$C/technicalFabricSmall_sheen_256.png" 479c3c65b1b9161701c5587cdfccf42a2de38d4d5365b6b904daf9ba8b7b9aab

# The neutral style's walking and running forward, backward and to the
# side, standing, and moving between them: the dataset's own files,
# unchanged, from Whirlwind's sample-assets release, which keeps a copy
# so a build never waits on where the dataset is hosted.
M="assets/mocap/100style"
have=0
for style in FW FR BW BR SW SR ID TR1; do
  [ -f "$M/Neutral_$style.bvh" ] && have=$((have + 1))
done
if [ $have -lt 8 ]; then
  mkdir -p "$M"
  fetch_from "https://github.com/omdxp/whirlwind/releases/download/sample-assets-1/100style-neutral.zip" "$M/neutral.zip" c8c35a55c7e10e0b598c40c6c42ce7dbe4a9cd41f9a1d8a9b6a7e8949c8c3357
  unpack "$M/neutral.zip" "$M"
  rm -f "$M/neutral.zip"
fi

# People talking, selling, waiting and sitting, from Carnegie Mellon's
# motion capture database, as a pinned copy of its BVH conversion has them.
CMU_BASE="https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/09a07f54f3bbb58797325f009282d0b2048a2871/data"
while read -r take want; do
  fetch_from "$CMU_BASE/$(printf '%03d' "$((10#${take%_*}))")/$take.bvh" "assets/mocap/cmu/$take.bvh" "$want"
done <<'TAKES'
15_06 171b1c9dabe0d044f1da669f1e00c7aeac17493b4a3eda1f89ebc1bf8b4f07cc
18_08 b57e6ba15cf2bde4e6e4233da53425dde6d91952fb2bff17a89c5fce18a1a0ce
18_12 66f8c02c2ecd501401fc8ce98b40c6e0f69b5ac410cf25edbe355d3f770dd646
19_08 ec71249b3b3315325a57268e3d26b8b06fc895007573d60b78a9805e3295b845
19_12 13094406c3fdf00b585d1c75e8494b69339e5dccf8c5e7f965c7f67f3a333a6e
22_13 bfc1508f1e38c24320c5225b0b9ec09b02669094f63602f1d60653baf43a6c7e
22_21 55639435a749d1785fdcbf9d3a77fe4b114c3d72824b17562b9e401b9352fa94
40_10 bae07b3e33b646f7b6cc14af8b041bf7e126e4b15c6802cf32dbb484a0fe2ec1
40_11 52300c763e14bde7cecc01558492c3db32f8b673a9f2f854d35b4086bec81b4b
79_16 dae3edf7a552050bea87b7d564cf3f5628ac6635a5579b54d219c664107dc12e
79_41 a3076a06805b3017d7b783916be9adcedaa9f47d404d9c0f6a97796fdbab44de
80_06 a305df964c4699150537f8fb06582201385704af9cdfbbb8ddacfafcd152ea95
80_08 e72c5894a867e629f8fc9d74793861243b0f915cd0682f0cf293f2e3ec6fc4c2
80_14 f311836d7549ad2dcba227b0687e0df6da7ea4c7dc404d59ae26d7f5d2456364
80_25 e62606b8bf3435eea1aaf6b0aaaa46d7e8b81b63cf2567eb0612b9e461d37faa
80_31 13af3e4a223968249780ade6bdf7f14d713bfbef1ca8314740e24da497af462e
80_44 b9bf5b69197ad5401c674cfd806cf18110bcca3f4474e505aa87c353c4d9cb44
80_48 eb1f870c3eaa54c36cae39890f362947eab6d7a72ae01dabc309ee4b941270a6
TAKES

HEAD_BASE="https://raw.githubusercontent.com/mrdoob/three.js/4500a366ccfd5a59aa2ed296c386fa42bb4edb8c/examples/models/gltf/LeePerrySmith"
H="assets/models/lee-perry-smith"
fetch_from "$HEAD_BASE/LeePerrySmith.glb" "$H/LeePerrySmith.glb" 402b8a8ac9f03232e6d64b5962929703a069daf99d3c49ac8eb0e48bedc9c576
fetch_from "$HEAD_BASE/Map-COL.jpg" "$H/Map-COL.jpg" e976d73b31407f8d0967412bf468019ed26a5d5a32cf5811aabff7e816458a65
fetch_from "$HEAD_BASE/Map-SPEC.jpg" "$H/Map-SPEC.jpg" cbb96b60e355b804d9b6c7338372d13ec8cc7adf664f50a00a3d32c66afd293a
fetch_from "$HEAD_BASE/Infinite-Level_02_Tangent_SmoothUV.jpg" "$H/Infinite-Level_02_Tangent_SmoothUV.jpg" 36925e51ad9b324b94e8faf4692da1b4132809f2762bb8d5bd549ffd215d4ca6
# Rob Tuytel's photogrammetry scan of a coastal boulder, Coast Rocks 05,
# from Poly Haven: its buffer, the scan at full detail, and its 2K
# textures, for the glTF kept beside them.
SCAN="https://dl.polyhaven.org/file/ph-assets/Models"
R="assets/models/coast-rocks"
mkdir -p "$R/textures"
fetch_from "$SCAN/gltf/8k/coast_rocks_05/coast_rocks_05.bin" "$R/coast_rocks_05.bin" c46b19d62dd5d42d5f03bc7508e22fdc00ec88fa197b4fdf8db8e40929ea13cc
fetch_from "$SCAN/jpg/2k/coast_rocks_05/coast_rocks_05_diff_2k.jpg" "$R/textures/coast_rocks_05_diff_2k.jpg" 3e95fdf0955df96007bddec6053ddb8809575426337ca3a10901649037f9e7c7
fetch_from "$SCAN/jpg/2k/coast_rocks_05/coast_rocks_05_arm_2k.jpg" "$R/textures/coast_rocks_05_arm_2k.jpg" e610fb57fa8539249432ba0435e6d8bd8df22833b423b8f33737d8143ef17d25
fetch_from "$SCAN/jpg/2k/coast_rocks_05/coast_rocks_05_nor_gl_2k.jpg" "$R/textures/coast_rocks_05_nor_gl_2k.jpg" 2392a5d3ace4365cb6b7d5fd533c5c214a5e5c0a6e4dbfc84565737888f2c5f0

# A surface's colour, normal and roughness maps from an ambientCG archive,
# into assets/textures/NAME as color.jpg, normal.jpg and roughness.jpg.
surface() {
  local asset="$1" name="$2" want="$3"
  local dir="assets/textures/$name"
  if [ -f "$dir/roughness.jpg" ]; then
    return
  fi
  mkdir -p "$dir"
  local zip="$dir/$asset.zip"
  fetch_from "https://ambientcg.com/get?file=${asset}_1K-JPG.zip" "$zip" "$want"
  local tmp="$dir/unpacked"
  mkdir -p "$tmp"
  unpack "$zip" "$tmp"
  mv "$tmp/${asset}_1K-JPG_Color.jpg" "$dir/color.jpg"
  mv "$tmp/${asset}_1K-JPG_NormalGL.jpg" "$dir/normal.jpg"
  mv "$tmp/${asset}_1K-JPG_Roughness.jpg" "$dir/roughness.jpg"
  rm -rf "$tmp" "$zip"
}

surface Bricks076C bricks 1e6e40cbadaf97d0be6cc0b1dd973feadf6f005192cb9f2e36470e1ef1458f0f
surface Concrete034 concrete 5839d284d94ffb8d2a56df742ec522b13dd311c52dbd42b8fd33f0409ceedb81
surface Plaster001 plaster 944b4831016e42ace4a89422e4e7190912ca2f7fed6f561354c48ec7bb54d3a4
surface Asphalt026C asphalt 4f437fd9134fdb810e6e92c16c52aa80eaaefee8d6fe917d8b5a178cb8a1d5fa
surface PavingStones138 paving 5e2aee8fde52a9f2799ff2f5036522d2d25673d235e1c42f86144bc5a8d83fdd
echo "assets ready"
