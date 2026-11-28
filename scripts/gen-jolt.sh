#!/usr/bin/env bash
# Regenerates src/jolt/jolt.fn, the Fun bindings to joltc, from the header
# scripts/fetch-jolt.sh puts in vendor/joltc. Run from the repository root
# after changing the pinned joltc.
set -euo pipefail

HEADER="vendor/joltc/include/joltc.h"
if [ ! -f "$HEADER" ]; then
  bash scripts/fetch-jolt.sh
fi
mkdir -p src/jolt
fun bindgen "$HEADER" -out src/jolt/jolt.fn -name Jolt -prefix JPH_
echo "wrote src/jolt/jolt.fn"
