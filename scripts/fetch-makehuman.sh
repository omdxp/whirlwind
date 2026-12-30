#!/usr/bin/env bash
# Downloads the MakeHuman community's asset packs scripts/blender/people.py
# dresses the valley's people from, skins, clothes, shoes, hair and
# features of faces, checks each against its SHA-256, and unpacks them
# into Blender's MPFB extension. The packs whose names end in cc0 are CC0
# and the rest CC BY; assets/makehuman/LICENSE.md says whose the pieces
# worn are. Run from the repository root as
# `scripts/fetch-makehuman.sh DATA`, DATA being the extension's user data
# folder; safe to run again.
set -euo pipefail

DATA="${1:?give the user data folder of MPFB}"
BASE="https://files.makehumancommunity.org/asset_packs"
ZIPS="assets/makehuman/zips"
mkdir -p "$ZIPS" "$DATA"

sha256() {
  if command -v sha256sum >/dev/null; then
    sha256sum "$1" | cut -d' ' -f1
  else
    shasum -a 256 "$1" | cut -d' ' -f1
  fi
}

# Unpacks the zip `$1` into the folder `$2`, with Windows's own tar where
# there's no unzip.
unpack() {
  if command -v unzip >/dev/null; then
    unzip -qo "$1" -d "$2"
  else
    "${SYSTEMROOT:-/c/Windows}/System32/tar.exe" -xf "$1" -C "$(cygpath -m "$2")"
  fi
}

while read -r pack want; do
  zip="$ZIPS/$(basename "$pack").zip"
  if [ ! -f "$zip" ] || [ "$(sha256 "$zip")" != "$want" ]; then
    echo "downloading $pack"
    curl -fsSL --connect-timeout 30 --retry 4 --retry-all-errors "$BASE/$pack.zip" -o "$zip"
    if [ "$(sha256 "$zip")" != "$want" ]; then
      rm -f "$zip"
      echo "fetch-makehuman: $pack doesn't match its checksum" >&2
      exit 1
    fi
  fi
  unpack "$zip" "$DATA"
done <<'PACKS'
skins01/skins01_cc0 7495ab99287053bd19ff1636114e64b608994d9f7437fea6cc75ea387f96dba9
skins02/skins02_cc0 1613f1ef3afca53094511d26620ed7cf1d2dedc29ed3d384d60bdebe250698ae
shirts01/shirts01_cc0 a5a723b0e84a109bb190fcfeac7f1de4138d875da3e30fe5b3340eac9f38bcd3
shirts02/shirts02_ccby d711ca9f73212de855257ac08422e1e0ccb802e5231315c2a360d0fcfea5033e
shirts03/shirts03_ccby b3ff3596723dbc87cb07389895da760b667cf413f2c67869ccb0cdfb82a79a8a
pants01/pants01_cc0 e4e0ec60db34f279be291a83cfd7b342a7c5cf09bb7676682a5f39f4f6ac4ad9
pants02/pants02_ccby 9dbcd65e03ab100977079b6960e91c334bed92e948aeda5423f11997a133904a
pants03/pants03_ccby 8753f0cd79a9987a6f490ec5621a4a392df90647ca504fa2c1a500f9c3c2f26a
skirts01/skirts01_cc0 293fa0c15e28e8dcea8dfff20cae31aa4b0d1268a6e6ba0a53a92ebb0f36c882
skirts02/skirts02_cc-by 20958a4669d88efc8295e2a4f5c97677f97ca47607478ee99e1a141525cff5b3
dress01/dress01_cc0 f49ba54a3c93acd3c3307cc5a96cfc65daf8abfed9212a7e580791d821c9e93a
dress02/dress02_cc-by 981f8b91d640415e7658ad700e987ecf28d5eb4e7337c02b715211ea483071b7
shoes01/shoes01_cc0 ded3f70428505eabbf1f6d7b5f61196a7366ef20757103d276ad0ed336c35ada
shoes02/shoes02_ccby 1b544d87dd8b3d3a9c8317e4f059be456491be979cbc9984fc53f403046f5061
shoes03/shoes03_ccby 7818b43a520a90bb0286aaa1e137ddb9bbe59640c3edbdf4d9d849064ec2761b
suits01/suits01_cc0 2b1d8676f3863b188e9eea98c1d8f234543d54c440e791d92b819f8ee1861f19
hair01/hair01_cc0 49445d69848a313ec41a9970f6a0fe4bcf925c9f1c6ef40a76f119c2e07940c9
hair02/hair02_ccby c681e5efd37df4007a52253a8d071aedbfe3b614f199d8dae4ae76d5bd7d95c9
hair03/hair03_ccby 776c277cb6bcebc32907e05fa94d119e48742cdc1c34183996fc3e65e17a2740
cheek01/cheek01_cc0 ee96e19850878bbacaa8ac2b6a8ea871b667d36b21ca079e74062385b8fae1e9
glasses01/glasses01_cc0 f215c58e09e31b7ee568c814067cb47704cee6da1f6fc01cffb8e9fca37bafdd
hats01/hats01_cc0 97b70d7bd90e74ee87a49faeb7c4a1b2762b311902974db575851daaae05b50e
bodyparts05/bodyparts05_cc0 262bba42246f85b2a91f493dd920296b258a3b4544eb495c91c4d08e57c528fd
PACKS
echo "people's clothes ready"
