#!/usr/bin/env bash
# Regenerates src/whirlwind/mods/wamr.fn, the Fun bindings to WAMR, from the header
# scripts/fetch-wamr.sh puts in vendor/wamr. Run from the repository root
# after changing the pinned WAMR.
set -euo pipefail

HEADER="vendor/wamr/include/wasm_export.h"
if [ ! -f "$HEADER" ]; then
  bash scripts/fetch-wamr.sh
fi
# WAMR leaves out what its build options turn off, so a function it
# lacks is left nil rather than failing the load.
fun bindgen "$HEADER" -out src/whirlwind/mods/wamr.fn -name Wamr -prefix wasm_runtime_ -allow-missing
echo "wrote src/whirlwind/mods/wamr.fn"
