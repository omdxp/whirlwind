// Running water, simulated: what the passes moving it and those drawing it
// share. The flow is a shallow-water simulation over the bed on a grid
// fixed in the world; ripples finer than it are two more things laid over
// it, a tile of small waves carried along by the flow, and a patch of
// centimetre cells round where the camera looks, where drops, hulls and
// splashes raise rings.
//
// Define RIVER_SET, the descriptor set the block is in, before including.

const float RIVER_G = 9.81;
// The tile of small waves: metres a side and texels a side.
const float RIVER_TILE = 9.0;
const uint RIVER_TILE_N = 512u;
// How far a second the light running water passes falls, by colour, a
// metre; and the light it scatters back.
const vec3 RIVER_ABSORB = vec3(0.34, 0.15, 0.205);
const vec3 RIVER_SCATTER = vec3(0.0098, 0.0128, 0.0094);
const uint RIVER_SPLASHES = 16u;
const uint RIVER_EMITTERS = 32u;
const uint RIVER_HULLS = 16u;
const uint RIVER_HULL_WIDTHS = 8u;

// Something hollow afloat: its middle, x and z, and the way its bow
// points; how long it is at the water; and half its width there at even
// steps from its stern to its bow.
struct RiverHull {
  vec4 at;
  vec4 size;
  vec4 widths[RIVER_HULL_WIDTHS / 4u];
};

layout(std140, set = RIVER_SET, binding = 0) uniform River {
  // The grid's corner, x and z, its cell in metres and the water's level.
  vec4 region;
  // Cells across x and z, the patch's cells a side, and splashes this
  // frame.
  uvec4 grid;
  // The patch's corner, x and z, its cell, and how hard it rains.
  vec4 patch_at;
  // How many cells the patch moved since last frame, how many places spray
  // rises from, and 1 when the camera is under the water.
  ivec4 shift;
  // Seconds run, the seconds this step moves, the flow's own speed, and
  // how many spray drops there are.
  vec4 time;
  // Each splash: where, how wide, and how hard, in metres of water moved.
  vec4 splashes[RIVER_SPLASHES];
  // Each place spray rises from: x and z, how wide, and how hard.
  vec4 emitters[RIVER_EMITTERS];
  // How many hulls float this frame, and each.
  uvec4 afloat;
  RiverHull hulls[RIVER_HULLS];
} river;

float river_hash(uvec3 v) {
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z;
  return float(v.x) * (1.0 / 4294967295.0);
}

// The grid's texture coordinates at `p`, x and z in the world.
vec2 river_uv(vec2 p) {
  return (p - river.region.xy) / (river.region.z * vec2(river.grid.xy));
}

// The patch's texture coordinates at `p`.
vec2 river_patch_uv(vec2 p) {
  return (p - river.patch_at.xy) / (river.patch_at.z * float(river.grid.z));
}
