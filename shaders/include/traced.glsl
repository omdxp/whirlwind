// What a ray needs of each instance of the top level, in its order: its
// diffuse colour with, in w, how metallic it is; what it glows with, with
// its roughness in w; where its vertices (eight floats each: position,
// normal, texture coordinates) and 32-bit indices are, as device addresses
// split in two; its material's textures, the first of its five in the
// array path tracing reads (base colour, metal and roughness, normal,
// emission, sheen), with its normal map's scale and 1 when it has one, and
// in w what the surface is (a `LOOK_` kind): the sea's first three slots
// hold its slopes, its waves and its slopes' moments, and flowing water
// has its speed in y and width in z; the parameters of its kind; its
// colour and, in w, how metallic it is, each with its textures' means; and
// what it glows with, with its emission texture's mean: those two for rays
// that shade what they meet without reading textures.
#ifndef TRACED_GLSL
#define TRACED_GLSL

// Textures the array of every material's textures holds, as
// `MAX_TRACED_TEXTURES` has it.
const uint TRACED_TEXTURES = 1024u;

struct TracedSurface {
  vec4 color;
  vec4 emissive;
  uvec4 geometry;
  vec4 material;
  vec4 look;
  vec4 albedo;
  vec4 glow;
};

#endif
