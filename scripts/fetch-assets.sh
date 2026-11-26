#!/usr/bin/env bash
# Downloads the sample model textures too large to keep in the repository,
# from a pinned commit of the Khronos glTF Sample Assets, and checks each
# against its SHA-256. They are CC0, as assets/models/lantern/LICENSE.md
# says. Run from the repository root; safe to run again.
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
  local path="$1" dest="$2" want="$3"
  if [ -f "$dest" ] && [ "$(sha256 "$dest")" = "$want" ]; then
    return
  fi
  echo "downloading $path"
  curl -fsSL "$BASE/$path" -o "$dest.part"
  if [ "$(sha256 "$dest.part")" != "$want" ]; then
    rm -f "$dest.part"
    echo "fetch-assets: $path doesn't match its checksum" >&2
    exit 1
  fi
  mv "$dest.part" "$dest"
}

L="assets/models/lantern"
fetch Lantern/glTF/Lantern_baseColor.png "$L/Lantern_baseColor.png" a2d6aa660f0b9ce46b3863e955248454e73be96063218b799af9f750e0f7be71
fetch Lantern/glTF/Lantern_emissive.png "$L/Lantern_emissive.png" eafa6390501d537f5bbcf92c64ad1c39d2493aef4508e9cc9d537771efe8bad7
fetch Lantern/glTF/Lantern_normal.png "$L/Lantern_normal.png" 3318a4d3bef8be53c192d87b7401145493774126c54a22e50e1269f9476065fa
fetch Lantern/glTF/Lantern_roughnessMetallic.png "$L/Lantern_roughnessMetallic.png" 01b8105756fd86f13e66602f85ee03e7e5daf22a8531f32bef8bbe678cf38cf6
echo "assets ready"
