// The sun's shadow, the clouds' as well as the world's. Built with
// RAY_QUERY, rays are traced to the sun through the scene's acceleration
// structure; otherwise three cascaded shadow maps sit side by side in one
// atlas, one for what moves, drawn every frame, and one kept for what
// doesn't.
//
// Include after frame.glsl and sky.glsl. A shader shading surfaces defines
// SUN_SHADOW_SURFACES first for `sunlight`; `sun_reaches` is always there.

#ifdef RAY_QUERY

// Everything drawn this frame, whether the camera sees it or not.
layout(set = 0, binding = 8) uniform accelerationStructureEXT scene;

// Whether a ray from `origin` along `toward` reaches the sky, 0 or 1. Every
// instance counts as opaque, so the first hit settles it.
float sky_visible(vec3 origin, vec3 toward, float tmin) {
  rayQueryEXT q;
  rayQueryInitializeEXT(
    q,
    scene,
    gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsOpaqueEXT,
    0xFF,
    origin,
    tmin,
    toward,
    1e6
  );
  while (rayQueryProceedEXT(q)) {
  }
  return rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT ? 1.0 : 0.0;
}

// The way to the middle of the sun.
vec3 toward_sun() {
  return -normalize(frame.light_dir.xyz);
}

// Whether the sun reaches the point `world` in the air, 0 or 1, toward its
// middle.
float sun_reaches(vec3 world) {
  return sky_visible(world, toward_sun(), 0.0) * cloud_shadow(world);
}

// How far what's drawn here may be from the full detail rays meet, metres,
// where that's known: more than a pixel's width where a virtual mesh's
// finer clusters aren't loaded.
float drawn_off = 0.0;

// How far off a surface at `world` rays leave it: clear of the full detail
// traced, which may lie either side of what's drawn.
float clear_of_detail(vec3 world) {
  float pixel_size = length(world - frame.eye.xyz) * 2.0 * frame.inv_proj[1][1] / frame.screen.y;
  return max(pixel_size * 2.0, drawn_off * 1.5);
}

// `p` moved off a surface with normal `n` by a few units in the last place
// of its own coordinates, so a ray leaving it can't meet the surface it
// leaves however far from the origin it is, with a fixed step near the
// origin where floats are dense. From Wächter and Binder, "A Fast and
// Robust Method for Avoiding Self-Intersection", Ray Tracing Gems ch. 6.
vec3 off_surface(vec3 p, vec3 n) {
  const float near_origin = 1.0 / 32.0;
  const float float_step = 1.0 / 65536.0;
  const float int_step = 256.0;
  ivec3 by = ivec3(int_step * n);
  vec3 stepped = vec3(
    intBitsToFloat(floatBitsToInt(p.x) + (p.x < 0.0 ? -by.x : by.x)),
    intBitsToFloat(floatBitsToInt(p.y) + (p.y < 0.0 ? -by.y : by.y)),
    intBitsToFloat(floatBitsToInt(p.z) + (p.z < 0.0 ? -by.z : by.z))
  );
  return vec3(
    abs(p.x) < near_origin ? p.x + float_step * n.x : stepped.x,
    abs(p.y) < near_origin ? p.y + float_step * n.y : stepped.y,
    abs(p.z) < near_origin ? p.z + float_step * n.z : stepped.z
  );
}

#ifdef SUN_SHADOW_SURFACES

#include "traced_bindings.glsl"
#include "weather.glsl"
#include "season.glsl"

// Whether the triangle a ray query is weighing, of a copy whose material
// alpha cuts, is there where the ray meets it: its base colour texture's
// alpha there at least the material's cutoff, which its surface holds in
// `glow.w`, 2 more for a copy that moved.
bool traced_alpha_holds(rayQueryEXT q) {
  TracedSurface hit = traced_surfaces[rayQueryGetIntersectionInstanceIdEXT(q, false)];
  uint prim = rayQueryGetIntersectionPrimitiveIndexEXT(q, false);
  ReflectIndices indices = ReflectIndices(hit.geometry.zw);
  ReflectFloats vertices = ReflectFloats(hit.geometry.xy);
  vec2 ta = reflect_uv(vertices, indices.i[prim * 3u]);
  vec2 tb = reflect_uv(vertices, indices.i[prim * 3u + 1u]);
  vec2 tc = reflect_uv(vertices, indices.i[prim * 3u + 2u]);
  vec2 bary = rayQueryGetIntersectionBarycentricsEXT(q, false);
  vec2 uv = ta * (1.0 - bary.x - bary.y) + tb * bary.x + tc * bary.y;
  uint slot = min(uint(hit.material.x), TRACED_TEXTURES - 1u);
  // A leaf that's down leaves its twig.
  if (abs(hit.material.w - 10.0) < 0.5 && leaf_fallen(hit.look, uv)) {
    return twig_there(uv, 0.0) > 0.5;
  }
  return textureLod(ray_textures[nonuniformEXT(slot)], uv, 0.0).a >= mod(hit.glow.w, 2.0);
}

// `sky_visible` for a surface's shadow: what alpha cuts away from a
// copy, as hair cut from cards, lets the ray through. It goes no further
// than `reach`.
float sky_visible_cut(vec3 origin, vec3 toward, float tmin, float reach) {
  rayQueryEXT q;
  rayQueryInitializeEXT(q, scene, gl_RayFlagsTerminateOnFirstHitEXT, 0xFF, origin, tmin, toward, reach);
  while (rayQueryProceedEXT(q)) {
    if (rayQueryGetIntersectionTypeEXT(q, false) == gl_RayQueryCandidateIntersectionTriangleEXT &&
        traced_alpha_holds(q)) {
      rayQueryConfirmIntersectionEXT(q);
    }
  }
  return rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT ? 1.0 : 0.0;
}

// Two numbers from 0 to 1 at `pixel` this frame, a point to draw a ray's
// way from. Each pixel starts anywhere, by a hash of where it is (Jarzynski
// and Olano, "Hash Functions for GPU Rendering", 2020), so what's left
// unsettled is fine even grain with no pattern to it, and its points fill
// the square evenly from frame to frame, by Roberts' sequence, so
// anti-aliasing's blend of frames settles fast. `bounce` 1 draws a ray's
// second leg, by the same sequence's next two numbers, so it goes no
// particular way for how the first went.
vec2 pixel_noise(vec2 pixel, float frame_index, int bounce) {
  uvec3 v = uvec3(uvec2(pixel), uint(bounce)) * 1664525u + 1013904223u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  vec2 still = vec2(v.xy >> 8u) / 16777216.0;
  vec2 stride = bounce == 1 ? vec2(0.6287067, 0.5385973) : vec2(0.8566749, 0.7338919);
  return fract(still + stride * mod(frame_index, 1024.0));
}

// How much of the sun reaches `world`, with geometric normal `n` and facing
// the sun by `nl`, 0 or 1 this frame: one ray toward a point on the sun's
// disc, a different one each frame and pixel, which anti-aliasing's blend
// of frames turns into the penumbra the sun's size casts. The ray starts
// off the surface by about a pixel's width there, as far as a virtual
// mesh's detail drawn may be from the full detail traced. Rays find what's in
// the way however far off `world` is, so `beyond` goes unused.
float sunlight(vec3 world, vec3 n, float nl, float beyond) {
  if (frame.quality.x <= 0.0) {
    return cloud_shadow(world);
  }
  vec3 sun = toward_sun();
  vec2 pixel = gl_FragCoord.xy;
  vec2 u = pixel_noise(pixel, frame.trace.y, 0);
  // A point uniformly on the sun's disc, its angular radius in trace.x.
  float r = frame.trace.x * sqrt(u.x);
  float a = 6.28318531 * u.y;
  vec3 side = normalize(abs(sun.y) < 0.99 ? cross(sun, vec3(0.0, 1.0, 0.0)) : cross(sun, vec3(1.0, 0.0, 0.0)));
  vec3 up = cross(side, sun);
  vec3 toward = normalize(sun + side * (r * cos(a)) + up * (r * sin(a)));
  vec3 facing = dot(n, toward) >= 0.0 ? n : -n;
  // The detail drawn may lie that far either side of what's traced; a ray
  // leaving at a grazing angle, as the low sun's does, runs that close to
  // the surface for a long way, so what it meets near its start is the
  // surface's own detail, not something in the way.
  float error = clear_of_detail(world);
  vec3 origin = off_surface(world + facing * error, facing);
  float grazing = max(dot(facing, toward), 0.08);
  float from = error / grazing;
  return sky_visible_cut(origin, toward, from, from + frame.quality.x) * cloud_shadow(world);
}

#endif

#else

// Depths as the sun sees them; compared here rather than by the sampler,
// which not every Vulkan implementation allows.
layout(set = 0, binding = 1) uniform sampler2D shadow_map;
// The same for what's kept from frame to frame, laid out the same way:
// the shadows of things that don't move, drawn again only when they or a
// cascade do.
layout(set = 0, binding = 6) uniform sampler2D shadow_cache;

// Where `world` falls in the atlas, lifted `lift` texels along `n`: its
// texture coordinates, kept a texel inside its cascade's third, and its
// depth as the sun sees it. The cascade its depth along the view picks
// is tried first, then each wider one, as a point off to the side or
// behind the camera, as a light probe sees, may still be in one. False
// where none covers it, which the sun then reaches.
bool sun_shadow_at(vec3 world, vec3 n, float lift, out vec2 uv, out float depth) {
  float d = dot(world - frame.eye.xyz, frame.view_dir.xyz);
  if (d > frame.cascade_ends.z) {
    return false;
  }
  int first = d < frame.cascade_ends.x ? 0 : (d < frame.cascade_ends.y ? 1 : 2);
  for (int c = first; c < 3; c++) {
    // The lift is in texels of this cascade, whose size its scale gives.
    mat4 lvp = frame.light_vp[c];
    float texel_world = 2.0 / (float(textureSize(shadow_map, 0).y) * length(vec3(lvp[0][0], lvp[1][0], lvp[2][0])));
    vec4 lp = lvp * vec4(world + n * texel_world * lift, 1.0);
    vec3 ndc = lp.xyz / lp.w;
    uv = vec2(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5);
    depth = ndc.z * 0.5 + 0.5;
    if (uv.x >= 0.0 && uv.x <= 1.0 && uv.y >= 0.0 && uv.y <= 1.0 && depth <= 1.0) {
      vec2 texel = 1.0 / vec2(textureSize(shadow_map, 0));
      uv.x = clamp((uv.x + float(c)) / 3.0, (float(c) + 0.0) / 3.0 + texel.x, (float(c) + 1.0) / 3.0 - texel.x);
      return true;
    }
  }
  return false;
}

// Whether neither map has anything nearer the sun than `depth` at `uv`.
float sun_lit_at(vec2 uv, float depth) {
  float nearest = min(textureLod(shadow_map, uv, 0.0).r, textureLod(shadow_cache, uv, 0.0).r);
  return depth <= nearest ? 1.0 : 0.0;
}

#ifdef SUN_SHADOW_SURFACES

// How much of the sun reaches `world`, with surface normal `n` and facing
// the sun by `nl`, 0 to 1, filtered over nine texels. Looked up a little
// off the surface, along its normal, more so where the sun grazes it, so
// a surface doesn't shadow itself. Further off than the maps hold, `beyond`
// of it does, eased into over the last of their reach.
float sunlight(vec3 world, vec3 n, float nl, float beyond) {
  vec2 uv;
  float depth;
  if (frame.quality.x <= 0.0 || !sun_shadow_at(world, n, 1.5 * (1.0 - nl * 0.5), uv, depth)) {
    return beyond * cloud_shadow(world);
  }
  vec2 texel = 1.0 / vec2(textureSize(shadow_map, 0));
  float lit = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      lit += sun_lit_at(uv + vec2(x, y) * texel, depth);
    }
  }
  float off = dot(world - frame.eye.xyz, frame.view_dir.xyz);
  return mix(lit / 9.0, beyond, smoothstep(0.8, 1.0, off / frame.cascade_ends.z)) * cloud_shadow(world);
}

#endif

// Whether the sun reaches the point `world` in the air, 0 or 1, from one
// texel.
float sun_reaches(vec3 world) {
  vec2 uv;
  float depth;
  if (frame.quality.x <= 0.0 || !sun_shadow_at(world, vec3(0.0), 0.0, uv, depth)) {
    return cloud_shadow(world);
  }
  return sun_lit_at(uv, depth) * cloud_shadow(world);
}

#endif
