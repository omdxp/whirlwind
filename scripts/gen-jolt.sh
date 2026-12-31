#!/usr/bin/env bash
# Regenerates src/whirlwind/physics/jolt.fn, the Fun bindings to joltc, from the header
# scripts/fetch-jolt.sh puts in vendor/joltc. Run from the repository root
# after changing the pinned joltc.
set -euo pipefail

HEADER="vendor/joltc/include/joltc.h"
if [ ! -f "$HEADER" ]; then
  bash scripts/fetch-jolt.sh
fi
fun bindgen "$HEADER" -out src/whirlwind/physics/jolt.fn -name Jolt -prefix JPH_
echo "wrote src/whirlwind/physics/jolt.fn"
