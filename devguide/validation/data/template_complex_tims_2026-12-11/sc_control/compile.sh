#!/usr/bin/env bash
# Local atom-only control. Run against an existing, authorized Rosetta checkout.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo 'Usage: bash compile.sh ROSETTA_ROOT NEW_SCRATCH_DIRECTORY' >&2
    exit 2
fi
root=$(realpath "$1")
src="$root/source/src"
here=$(dirname "$(realpath "$0")")
test "$(git -C "$root" rev-parse HEAD)" = fc9354ee62a3fdf4d91a294e25b95203d791af83
git -C "$root" diff --quiet HEAD -- source/src database/scoring/score_functions/sc/sc_radii.lib
mkdir -m 700 "$2"
work=$(realpath "$2")
# Only infrastructure headers are shadowed. No calculator or numerical
# header is modified. Non-atom input routes abort in support.hh.
for name in core/pose/Pose core/conformation/Residue core/kinematics/FoldTree \
    utility/exit utility/excn/Exceptions utility/io/izstream utility/string_util \
    basic/Tracer basic/database/open basic/gpu/Timer; do
    mkdir -p "$work/headers/$(dirname "$name")"
    touch "$work/headers/$name.hh"
done
g++ -std=c++17 -O2 -DPTR_STD -DNDEBUG -I"$work/headers" -I"$src/platform/linux" -I"$src" \
    -include "$here/support.hh" "$src/core/scoring/sc/MolecularSurfaceCalculator.cc" \
    "$src/core/scoring/sc/ShapeComplementarityCalculator.cc" "$here/control.cc" -o "$work/control"
sha256sum "$work/control"
