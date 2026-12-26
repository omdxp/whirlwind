// The fog volume: a grid of froxels along the camera's frustum, each
// holding the light the fog scatters toward the eye between the eye and
// the froxel's far side, and the share of what's behind that gets through.
// Slices are spaced evenly up to `start` metres from the eye, then
// further apart going out to `far`, so each is about as deep on screen.
// Each froxel takes two words, four half floats: the light, then the
// share.

// The depth along the view of slice boundary `k`, from 0 at the eye to
// `slices` at `far`.
float fog_slice_depth(float k, float slices, float start, float far) {
  if (k <= 1.0) {
    return start * k;
  }
  return start * pow(far / start, (k - 1.0) / (slices - 1.0));
}

// The slice boundary at depth `t` along the view, the inverse of
// `fog_slice_depth`.
float fog_slice_at(float t, float slices, float start, float far) {
  if (t <= start) {
    return t / start;
  }
  return 1.0 + (slices - 1.0) * log(t / start) / log(far / start);
}

// The fog's thickness against its thickness at height zero, on average
// from height `y0` to `y1`: thinning exponentially going up by `falloff`,
// and no thicker below zero than at it. A slice far off may be hundreds
// of metres deep and the fog lie in the last few of them, which its
// thickness anywhere in the slice would miss or count for all of it.
float fog_mean(float y0, float y1, float falloff) {
  float lo = min(y0, y1);
  float hi = max(y0, y1);
  float below = max(min(hi, 0.0) - lo, 0.0);
  float a = max(lo, 0.0);
  float b = max(hi, 0.0);
  float up = b - a;
  float x = up * falloff;
  // The exponential's integral over its height, or, near level, itself.
  float above = x < 1e-3 ? up * exp(-a * falloff) : (exp(-a * falloff) - exp(-b * falloff)) / falloff;
  float span = hi - lo;
  return span < 1e-4 ? exp(-a * falloff) : (below + above) / span;
}

uint fog_index(uvec3 at, uvec3 grid) {
  return (at.z * grid.y + at.y) * grid.x + at.x;
}

vec4 fog_unpack(uvec2 w) {
  return vec4(unpackHalf2x16(w.x), unpackHalf2x16(w.y));
}

uvec2 fog_pack(vec4 v) {
  return uvec2(packHalf2x16(v.xy), packHalf2x16(v.zw));
}
