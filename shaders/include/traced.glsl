// What a ray needs of each instance of the top level, in its order: its
// diffuse colour with, in w, how metallic it is; what it glows with, with
// its roughness in w; where its vertices (eight floats each: position,
// normal, texture coordinates) and 32-bit indices are, as device addresses
// split in two; and its material's textures, the first of its four in the
// array path tracing reads (base colour, metal and roughness, normal,
// emission), with its normal map's scale and 1 when it has one, and in w 1
// for the sea, whose first three slots hold its slopes, its waves and its
// slopes' moments, or 2 for flowing water, its speed in y and width in z.
#ifndef TRACED_GLSL
#define TRACED_GLSL

struct TracedSurface {
  vec4 color;
  vec4 emissive;
  uvec4 geometry;
  vec4 material;
};

#endif
