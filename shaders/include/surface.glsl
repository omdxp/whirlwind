// A glTF metallic-roughness material lit by the sun and the sky: GGX
// specular with Smith shadowing and Schlick's Fresnel and Lambert diffuse
// from the sun; from the sky, its irradiance for diffuse and, for
// specular, the sky along the reflection blurred toward that irradiance as
// roughness grows, weighted by an analytic fit of the split-sum
// environment BRDF; emission; then fog, in linear light. Normal maps are
// applied in a frame made from how position and texture coordinates change
// across the screen, so meshes need no tangents. The sun's light is
// shadowed by three cascaded shadow maps side by side in one atlas, each
// filtered over nine texels: one for what moves, drawn every frame, and
// one kept for what doesn't. Point lights add their own light,
// unshadowed, read from the cluster the point falls in.
//
// Include after frame.glsl, sky.glsl, fog.glsl, gi.glsl and lights.glsl.
// Textures are read with the gradients the surface carries; define
// SURFACE_IMPLICIT_LOD first to let a fragment shader's own derivatives
// pick their level instead.

// Depths as the sun sees them; compared here rather than by the sampler,
// which not every Vulkan implementation allows.
layout(set = 0, binding = 1) uniform sampler2D shadow_map;
// The same for what's kept from frame to frame, laid out the same way:
// the shadows of things that don't move, drawn again only when they or a
// cascade do.
layout(set = 0, binding = 6) uniform sampler2D shadow_cache;

layout(set = 1, binding = 0) uniform sampler2D base_tex;
layout(set = 1, binding = 1) uniform sampler2D metal_rough_tex;
layout(set = 1, binding = 2) uniform sampler2D normal_tex;
layout(set = 1, binding = 3) uniform sampler2D emissive_tex;

// A point on a surface to shade: where it is, its normal and texture
// coordinates, how position and texture coordinates change a pixel right
// and a pixel down, its instance's material, and the pixel it covers.
struct Surface {
  vec3 world;
  vec3 normal;
  vec2 uv;
  vec3 world_dx;
  vec3 world_dy;
  vec2 uv_dx;
  vec2 uv_dy;
  // Base color, emission, and metallic, roughness, normal scale and 1
  // when there is a normal texture.
  vec4 base;
  vec4 emissive;
  vec4 params;
  vec2 pixel;
};

#ifdef SURFACE_IMPLICIT_LOD
#define SURFACE_SAMPLE(tex, s) texture(tex, (s).uv)
#else
#define SURFACE_SAMPLE(tex, s) textureGrad(tex, (s).uv, (s).uv_dx, (s).uv_dy)
#endif

const float PI = 3.14159265;

vec3 mapped_normal(Surface s, vec3 n) {
  vec3 dp2perp = cross(s.world_dy, n);
  vec3 dp1perp = cross(n, s.world_dx);
  vec3 t = dp2perp * s.uv_dx.x + dp1perp * s.uv_dy.x;
  vec3 b = dp2perp * s.uv_dx.y + dp1perp * s.uv_dy.y;
  float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
  vec3 m = SURFACE_SAMPLE(normal_tex, s).xyz * 2.0 - 1.0;
  m.xy *= s.params.z;
  return normalize(mat3(t * scale, b * scale, n) * m);
}

// How much of the sun reaches `world`, with surface normal `n` and facing
// the sun by `nl`, 0 to 1.
float sunlight(vec3 world, vec3 n, float nl) {
  float d = dot(world - frame.eye.xyz, frame.view_dir.xyz);
  if (d > frame.cascade_ends.z) {
    return 1.0;
  }
  int c = d < frame.cascade_ends.x ? 0 : (d < frame.cascade_ends.y ? 1 : 2);
  // Looked up a little off the surface, along its normal, more so where
  // the sun grazes it, so a surface doesn't shadow itself. The offset is
  // a texel and a half of this cascade, whose size its scale gives.
  mat4 lvp = frame.light_vp[c];
  float texel_world = 2.0 / (float(textureSize(shadow_map, 0).y) * length(vec3(lvp[0][0], lvp[1][0], lvp[2][0])));
  vec3 lifted = world + n * texel_world * 1.5 * (1.0 - nl * 0.5);
  vec4 lp = lvp * vec4(lifted, 1.0);
  vec3 ndc = lp.xyz / lp.w;
  vec2 uv = vec2(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5);
  float depth = ndc.z * 0.5 + 0.5;
  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0 || depth > 1.0) {
    return 1.0;
  }
  vec2 size = vec2(textureSize(shadow_map, 0));
  vec2 texel = 1.0 / size;
  // Kept a texel inside this cascade's third of the atlas.
  uv.x = clamp((uv.x + float(c)) / 3.0, (float(c) + 0.0) / 3.0 + texel.x, (float(c) + 1.0) / 3.0 - texel.x);
  // Lit only where neither map has anything nearer the sun.
  float lit = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      vec2 at = uv + vec2(x, y) * texel;
      float nearest = min(texture(shadow_map, at).r, texture(shadow_cache, at).r);
      lit += depth <= nearest ? 1.0 : 0.0;
    }
  }
  return lit / 9.0;
}

float ggx(float nh, float a) {
  float a2 = a * a;
  float d = nh * nh * (a2 - 1.0) + 1.0;
  return a2 / (PI * d * d);
}

float smith(float nv, float nl, float rough) {
  float k = (rough + 1.0) * (rough + 1.0) / 8.0;
  return nv / (nv * (1.0 - k) + k) * nl / (nl * (1.0 - k) + k);
}

// The light of one point light reaching `world`, facing `n`, seen along
// `v`, with base color `base`, `metallic`, roughness `rough` and normal
// reflectance `f0`: falling off with the square of the distance, and
// smoothly to nothing at the light's range.
vec3 point_light(PointLight light, vec3 world, vec3 n, vec3 v, vec3 base, float metallic, float rough, vec3 f0) {
  vec3 to_light = light.pos_range.xyz - world;
  float d2 = dot(to_light, to_light);
  float range = light.pos_range.w;
  float fade = clamp(1.0 - (d2 * d2) / (range * range * range * range), 0.0, 1.0);
  float falloff = fade * fade / (d2 + 1.0);
  if (falloff <= 0.0) {
    return vec3(0.0);
  }
  vec3 l = to_light * inversesqrt(d2);
  vec3 h = normalize(l + v);
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  vec3 fresnel = f0 + (1.0 - f0) * pow(1.0 - max(dot(v, h), 0.0), 5.0);
  vec3 specular = ggx(max(dot(n, h), 0.0), rough * rough) * smith(nv, nl, rough) * fresnel / (4.0 * nv * max(nl, 1e-4));
  vec3 diffuse = (1.0 - fresnel) * (1.0 - metallic) * base / PI;
  return (diffuse + specular) * light.color.rgb * nl * falloff;
}

// The light leaving `s` toward the eye, fogged, with its base color's
// alpha.
vec4 shade_surface(Surface s) {
  vec4 base = SURFACE_SAMPLE(base_tex, s) * s.base;
  vec3 mr = SURFACE_SAMPLE(metal_rough_tex, s).rgb;
  float metallic = clamp(s.params.x * mr.b, 0.0, 1.0);
  float rough = clamp(s.params.y * mr.g, 0.04, 1.0);
  vec3 geometric = normalize(s.normal);
  vec3 n = geometric;
  if (s.params.w > 0.5) {
    n = mapped_normal(s, n);
  }
  vec3 v = normalize(frame.eye.xyz - s.world);
  vec3 l = normalize(-frame.light_dir.xyz);
  vec3 h = normalize(l + v);
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  float nh = max(dot(n, h), 0.0);
  float vh = max(dot(v, h), 0.0);
  vec3 f0 = mix(vec3(0.04), base.rgb, metallic);
  vec3 fresnel = f0 + (1.0 - f0) * pow(1.0 - vh, 5.0);
  vec3 specular = ggx(nh, rough * rough) * smith(nv, nl, rough) * fresnel / (4.0 * nv * max(nl, 1e-4));
  vec3 diffuse = (1.0 - fresnel) * (1.0 - metallic) * base.rgb / PI;
  vec3 direct = (diffuse + specular) * frame.light_color.rgb * nl * sunlight(s.world, geometric, nl);
  // Karis's fit of the split-sum environment BRDF.
  vec4 rr = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
  float a004 = min(rr.x * rr.x, exp2(-9.28 * nv)) * rr.x + rr.y;
  vec2 env_brdf = vec2(-1.04, 1.04) * a004 + rr.zw;
  vec3 reflected = reflect(-v, n);
  vec3 env = mix(sky_color(reflected), sky_irradiance(reflected), rough * rough);
  // Light from all round: the probes' where they're on and captured, the
  // sky's otherwise.
  vec3 around = sky_irradiance(n);
  if (frame.gi_grid.w != 0) {
    around = probes_light(s.world, n, around);
  }
  vec3 ambient = (1.0 - metallic) * base.rgb * around +
    env * (f0 * env_brdf.x + env_brdf.y);
  // The point lights listed for this point's cluster.
  uvec2 tile = min(uvec2(s.pixel / frame.screen.xy * vec2(CLUSTERS_X, CLUSTERS_Y)), uvec2(CLUSTERS_X - 1u, CLUSTERS_Y - 1u));
  float depth = dot(s.world - frame.eye.xyz, frame.view_dir.xyz);
  uint cluster = (cluster_slice(depth) * CLUSTERS_Y + tile.y) * CLUSTERS_X + tile.x;
  uint listed = frame.light_info.x > 0u ? cluster_counts[cluster] : 0u;
  for (uint i = 0u; i < listed; i++) {
    direct += point_light(lights[cluster_lights[cluster * CLUSTER_LIGHTS + i]], s.world, n, v, base.rgb, metallic, rough, f0);
  }
  vec3 emitted = SURFACE_SAMPLE(emissive_tex, s).rgb * s.emissive.rgb;
  return vec4(fogged(direct + ambient + emitted, s.world), base.a);
}
