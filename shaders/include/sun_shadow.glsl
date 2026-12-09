// The sun's shadow: three cascaded shadow maps side by side in one atlas,
// one for what moves, drawn every frame, and one kept for what doesn't.
//
// Include after frame.glsl.

// Depths as the sun sees them; compared here rather than by the sampler,
// which not every Vulkan implementation allows.
layout(set = 0, binding = 1) uniform sampler2D shadow_map;
// The same for what's kept from frame to frame, laid out the same way:
// the shadows of things that don't move, drawn again only when they or a
// cascade do.
layout(set = 0, binding = 6) uniform sampler2D shadow_cache;

// Where `world` falls in the atlas, lifted `lift` texels along `n`: its
// texture coordinates, kept a texel inside its cascade's third, and its
// depth as the sun sees it. False where no cascade covers it, which the
// sun then reaches.
bool sun_shadow_at(vec3 world, vec3 n, float lift, out vec2 uv, out float depth) {
  float d = dot(world - frame.eye.xyz, frame.view_dir.xyz);
  if (d > frame.cascade_ends.z) {
    return false;
  }
  int c = d < frame.cascade_ends.x ? 0 : (d < frame.cascade_ends.y ? 1 : 2);
  // The lift is in texels of this cascade, whose size its scale gives.
  mat4 lvp = frame.light_vp[c];
  float texel_world = 2.0 / (float(textureSize(shadow_map, 0).y) * length(vec3(lvp[0][0], lvp[1][0], lvp[2][0])));
  vec4 lp = lvp * vec4(world + n * texel_world * lift, 1.0);
  vec3 ndc = lp.xyz / lp.w;
  uv = vec2(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5);
  depth = ndc.z * 0.5 + 0.5;
  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0 || depth > 1.0) {
    return false;
  }
  vec2 texel = 1.0 / vec2(textureSize(shadow_map, 0));
  uv.x = clamp((uv.x + float(c)) / 3.0, (float(c) + 0.0) / 3.0 + texel.x, (float(c) + 1.0) / 3.0 - texel.x);
  return true;
}

// Whether neither map has anything nearer the sun than `depth` at `uv`.
float sun_lit_at(vec2 uv, float depth) {
  float nearest = min(textureLod(shadow_map, uv, 0.0).r, textureLod(shadow_cache, uv, 0.0).r);
  return depth <= nearest ? 1.0 : 0.0;
}

// How much of the sun reaches `world`, with surface normal `n` and facing
// the sun by `nl`, 0 to 1, filtered over nine texels. Looked up a little
// off the surface, along its normal, more so where the sun grazes it, so
// a surface doesn't shadow itself.
float sunlight(vec3 world, vec3 n, float nl) {
  vec2 uv;
  float depth;
  if (!sun_shadow_at(world, n, 1.5 * (1.0 - nl * 0.5), uv, depth)) {
    return 1.0;
  }
  vec2 texel = 1.0 / vec2(textureSize(shadow_map, 0));
  float lit = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      lit += sun_lit_at(uv + vec2(x, y) * texel, depth);
    }
  }
  return lit / 9.0;
}

// Whether the sun reaches the point `world` in the air, 0 or 1, from one
// texel.
float sun_reaches(vec3 world) {
  vec2 uv;
  float depth;
  if (!sun_shadow_at(world, vec3(0.0), 0.0, uv, depth)) {
    return 1.0;
  }
  return sun_lit_at(uv, depth);
}
