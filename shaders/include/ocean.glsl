// The ocean's waves, after Tessendorf, "Simulating Ocean Water" (2001): a
// Phillips spectrum of waves for the wind, each wave moving at the speed
// deep water gives its length, summed by inverse FFTs over a square tile
// that repeats across the sea. What the passes share.

// Waves along each side of the tile, a power of two.
const uint OCEAN_N = 256u;
const float OCEAN_G = 9.81;
const float OCEAN_PI = 3.14159265;

// What every pass of the simulation takes: the wind, x and z in metres a
// second, the tile's size in metres and the time in seconds; how choppy
// the crests are, from 0 for round waves, how tall the waves are against
// the spectrum's own, how fast foam fades, a share a second, and which
// way an FFT pass runs, 0 along rows and 1 down columns; and in `extra`,
// the frame's seconds since the last, for the foam, and the stretching
// below which crests break, set by the wind, how far round the whirlpool
// has turned, and 1 where the grid is centred on that.
struct OceanPush {
  vec4 wind;
  vec4 params;
  vec4 extra;
};

// The wave number of the tile's texel `m`, `n`, its middle at the tile's
// middle, in radians a metre.
vec2 ocean_k(uvec2 mn, float tile) {
  vec2 centred = vec2(mn) - vec2(float(OCEAN_N / 2u));
  return centred * (2.0 * OCEAN_PI / tile);
}

// Vertices along each side of the grid the sea is drawn with.
const uint OCEAN_GRID = 257u;
