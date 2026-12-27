// How running water looks, for drawing its surface from over it and from
// under it: its ripples where it flows, the light its waves gather on the
// bed, and what lies behind it.
//
// Include after river.glsl with RIVER_SET, and frame.glsl.

layout(set = RIVER_SET, binding = 1) uniform sampler2D river_flow;
layout(set = RIVER_SET, binding = 2) uniform sampler2D river_water;
layout(set = RIVER_SET, binding = 3) uniform sampler2D river_tile;
layout(set = RIVER_SET, binding = 4) uniform sampler2D river_patch;
// What's drawn behind the water, and how far along the view it is, in w.
layout(set = RIVER_SET, binding = 5) uniform sampler2D river_behind;

// The tile's slopes spread this much over all its waves, squared.
const float RIVER_SPREAD = 0.032;

// The tile at `p`, x and z in the world, carried along by the flow `v`:
// two copies a while apart, each brought back before it's drawn out of
// shape, one fading in as the other fades out; `scale` times as large as
// made, read at the level `lod` or, below 0, the one a pixel sees.
vec4 river_ripples(vec2 p, vec2 v, float scale, float lod) {
  const float SPAN = 2.4;
  vec4 sum = vec4(0.0);
  float t = river.time.x / SPAN + river_hash(uvec3(uint(scale * 100.0), 1u, 1u));
  for (int k = 0; k < 2; k++) {
    float ph = fract(t + 0.5 * float(k));
    vec2 uv = (p - v * (ph - 0.5) * SPAN) / (RIVER_TILE * scale) + vec2(0.37, 0.61) * (float(k) + floor(t + 0.5 * float(k)));
    float w = 1.0 - abs(2.0 * ph - 1.0);
    sum += w * (lod < 0.0 ? texture(river_tile, uv) : textureLod(river_tile, uv, lod));
  }
  return sum;
}

// How many metres inside a floating hull `p`, x and z in the world, is; out
// on the water it's below 0.
float river_in_hull(vec2 p) {
  float most = -1e3;
  for (uint i = 0u; i < river.afloat.x; i++) {
    RiverHull h = river.hulls[i];
    vec2 d = p - h.at.xy;
    float along = dot(d, h.at.zw);
    float across = abs(d.y * h.at.z - d.x * h.at.w);
    float end = h.size.x * 0.5 - abs(along);
    if (end < -0.5 || across > h.size.x) {
      continue;
    }
    float k = clamp(along / h.size.x + 0.5, 0.0, 1.0) * float(RIVER_HULL_WIDTHS - 1u);
    uint a = min(uint(k), RIVER_HULL_WIDTHS - 2u);
    uint b = a + 1u;
    float wide = mix(h.widths[a / 4u][a % 4u], h.widths[b / 4u][b % 4u], k - float(a));
    most = max(most, min(wide - across, end));
  }
  return most;
}

// The way the sun's light runs once it's in the water.
vec3 river_sun_down() {
  return refract(normalize(frame.light_dir.xyz), vec3(0.0, 1.0, 0.0), 1.0 / 1.33);
}

// How much of the sun's light the waves gather at `p`, under the water:
// 1 as much as falls on it, more along the bright lines they draw.
float river_caustics(vec3 p, vec2 v, float lod) {
  float under = max(river.region.w - p.y, 0.0);
  vec3 down = river_sun_down();
  vec2 at = p.xz - down.xz * under / max(-down.y, 0.3);
  float deep = min(under, 1.6);
  float bend = river_ripples(at, v, 1.0, lod).w + 0.7 * river_ripples(at.yx + 4.1, v.yx, 0.61, lod).w;
  float spread = 1.0 + 0.25 * deep * bend * 1.6;
  float lit = 1.0 / max(abs(spread), 0.22);
  return mix(1.0, lit, smoothstep(0.02, 0.25, under));
}

// The point `along` metres down the view at `uv` across the frame.
vec3 river_point(vec2 uv, float along) {
  vec4 far = frame.inv_view_proj * vec4(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  return frame.eye.xyz + d * along / max(dot(d, frame.view_dir.xyz), 1e-3);
}

// Where `p` is across the frame.
vec2 river_screen(vec3 p) {
  vec4 clip = frame.view_proj * vec4(p, 1.0);
  return vec2(clip.x, -clip.y) / max(clip.w, 1e-3) * 0.5 + 0.5;
}
