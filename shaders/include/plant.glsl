// What's drawn as a plant: how the wind moves it, and how one model of it
// dissolves into another.
//
// Include after frame.glsl.
#ifndef PLANT_GLSL
#define PLANT_GLSL

// How far the wind moves what stands `height` metres over its foot, at
// `foot` on the ground, `p` in the world, leaning `give` metres a metre up:
// gusts crossing the land lean it whole, and its leaves shake besides.
vec3 wind_moves(vec3 p, vec3 foot, float height, float give, bool leaf) {
  float blows = length(frame.wind.xy);
  if (blows <= 0.0 || give <= 0.0) {
    return vec3(0.0);
  }
  vec2 way = frame.wind.xy / blows;
  float t = frame.wind.z;
  float along = dot(foot.xz, way);
  float across = dot(foot.xz, vec2(-way.y, way.x));
  // Gusts some tens of metres long, passing at the wind's own pace.
  float gust = 0.55 + 0.45 * sin(along * 0.11 - t * 1.1 + 2.0 * sin(across * 0.045 + t * 0.13));
  float own = dot(foot.xz, vec2(1.73, 2.91));
  float sways = 0.6 * gust + 0.3 * gust * sin(t * 1.9 / (0.6 + 0.07 * height) + own);
  float lean = give * blows * pow(max(height, 0.0), 1.5);
  vec3 moved = vec3(way.x, 0.0, way.y) * lean * sways;
  moved.xz += vec2(-way.y, way.x) * lean * 0.22 * sin(t * 1.3 / (0.6 + 0.07 * height) + own * 1.7);
  if (leaf && height > 1.5) {
    vec3 q = p * 2.3 + own;
    moved += 0.018 * blows * gust * sin(vec3(5.1, 6.3, 4.3) * t + q.yzx * 2.0 + q);
  }
  return moved;
}

// Whether the pixel at `pixel` is left out of a copy only `share` of which
// is drawn: 1 draws all of it. Below 0, it's the part a copy with the rest
// of the share leaves out, so the two together cover every pixel.
bool dissolved(float share, vec2 pixel) {
  if (share >= 1.0) {
    return false;
  }
  float at = fract(52.9829189 * fract(dot(pixel + 5.588238 * mod(frame.trace.y, 64.0), vec2(0.06711056, 0.00583715))));
  return share >= 0.0 ? at >= share : at < 1.0 + share;
}

#endif
