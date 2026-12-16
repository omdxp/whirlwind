// A glTF metallic-roughness material lit by the sun and the sky: GGX
// specular with Smith shadowing and Schlick's Fresnel and Lambert diffuse
// from the sun; from the sky, its irradiance for diffuse and, for
// specular, the sky along the reflection blurred toward that irradiance as
// roughness grows, weighted by an analytic fit of the split-sum
// environment BRDF, or, where rays are traced and the surface is smooth,
// what its reflection meets; emission; then fog, in linear light, unless a
// fog volume draws it afterwards. Normal maps are applied in a frame made from
// how position and texture coordinates change across the screen, so
// meshes need no tangents. The sun's light is shadowed by three cascaded
// shadow maps, each filtered over nine texels. Point lights add their own
// light, unshadowed, read from the cluster the point falls in.
//
// Include after frame.glsl, sky.glsl, fog.glsl, gi.glsl and lights.glsl.
// Textures are read with the gradients the surface carries; define
// SURFACE_IMPLICIT_LOD first to let a fragment shader's own derivatives
// pick their level instead.

#define SUN_SHADOW_SURFACES
#include "sun_shadow.glsl"
#include "weather.glsl"
#include "water_flow.glsl"
#ifdef RAY_QUERY
#include "reflections.glsl"
#endif

layout(set = 1, binding = 0) uniform sampler2D base_tex;
layout(set = 1, binding = 1) uniform sampler2D metal_rough_tex;
layout(set = 1, binding = 2) uniform sampler2D normal_tex;
layout(set = 1, binding = 3) uniform sampler2D emissive_tex;
layout(set = 1, binding = 4) uniform sampler2D sheen_tex;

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
  // Base color, emission with in w what the surface is (a `LOOK_`
  // kind), metallic, roughness, normal scale and 1 when there is a normal
  // texture, and the parameters of its kind.
  vec4 base;
  vec4 emissive;
  vec4 params;
  vec4 look;
  vec2 pixel;
};

#ifdef SURFACE_IMPLICIT_LOD
#define SURFACE_SAMPLE(tex, s) texture(tex, (s).uv)
#else
#define SURFACE_SAMPLE(tex, s) textureGrad(tex, (s).uv, (s).uv_dx, (s).uv_dy)
#endif

const float PI = 3.14159265;

#include "looks.glsl"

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
// `v`, with base color `base`, `metallic`, roughness `rough`, normal
// reflectance `f0` and `sheen` (none when black): falling off with the
// square of the distance, and smoothly to nothing at the light's range.
vec3 point_light(PointLight light, vec3 world, vec3 n, vec3 v, vec3 base, float metallic, float rough, vec3 f0, vec4 sheen) {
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
  vec3 layered = (diffuse + specular) * sheen_scaling(sheen, nv, nl) + sheen_lobe(sheen, n, v, l);
  return layered * light.color.rgb * nl * falloff;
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
  float kind = s.emissive.w;
  // Cloth's sheen, its color and roughness; none on anything else.
  vec4 sheen = vec4(0.0);
  if (look_is(kind, LOOK_CLOTH)) {
    sheen = s.look * SURFACE_SAMPLE(sheen_tex, s);
  }
  // Flowing water, as a river is: its width and speed in its emission, as
  // it doesn't glow.
  if (look_is(kind, LOOK_WATER)) {
    vec3 flowing;
    flowing_water(s.uv, s.emissive.x, s.emissive.y, n, flowing, rough);
    base.rgb = flowing;
    metallic = 0.0;
  }
  // Rain wets what isn't water already, as the sea and rivers are.
  if (!look_is(kind, LOOK_SEA) && !look_is(kind, LOOK_WATER)) {
    vec3 wetted = base.rgb;
    wet_surface(s.world, geometric, n, wetted, rough, metallic);
    base.rgb = wetted;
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
  vec3 layered = (diffuse + specular) * sheen_scaling(sheen, nv, nl) + sheen_lobe(sheen, n, v, l);
  vec3 direct = layered * frame.light_color.rgb * nl * sunlight(s.world, geometric, nl);
  // Karis's fit of the split-sum environment BRDF.
  vec4 rr = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
  float a004 = min(rr.x * rr.x, exp2(-9.28 * nv)) * rr.x + rr.y;
  vec2 env_brdf = vec2(-1.04, 1.04) * a004 + rr.zw;
  vec3 reflected = reflect(-v, n);
  // The sky without the sun's disk, whose light the sun's own specular
  // above already gives.
  vec3 env = mix(sky_light_rough(reflected, rough), sky_irradiance(reflected), rough * rough);
#ifdef RAY_QUERY
  // Where rays are traced, what a smooth surface reflects is what's there.
  float share = traced_share(rough);
  if (share > 0.0) {
    env = mix(env, traced_reflection(s.world, geometric, n, v, rough, s.pixel), share);
  }
#endif
  // Light from all round: the probes' where they're on and captured, the
  // sky's otherwise.
  vec3 around = sky_irradiance(n);
  if (frame.gi_grid.w != 0) {
    around = probes_light(s.world, n, around);
  }
  // The sheen's own share of the light from all round, broad as its lobe
  // is, over what it leaves of the layer beneath.
  vec3 ambient = ((1.0 - metallic) * base.rgb * around + env * (f0 * env_brdf.x + env_brdf.y)) *
    sheen_scaling(sheen, nv, nv) + sheen.rgb * sheen_albedo(nv, sheen.a) * around;
  // The point lights listed for this point's cluster.
  uvec2 tile = min(uvec2(s.pixel / frame.screen.xy * vec2(CLUSTERS_X, CLUSTERS_Y)), uvec2(CLUSTERS_X - 1u, CLUSTERS_Y - 1u));
  float depth = dot(s.world - frame.eye.xyz, frame.view_dir.xyz);
  uint cluster = (cluster_slice(depth) * CLUSTERS_Y + tile.y) * CLUSTERS_X + tile.x;
  uint listed = frame.light_info.x > 0u ? cluster_counts[cluster] : 0u;
  for (uint i = 0u; i < listed; i++) {
    direct += point_light(lights[cluster_lights[cluster * CLUSTER_LIGHTS + i]], s.world, n, v, base.rgb, metallic, rough, f0, sheen);
  }
  vec3 emitted = look_is(kind, LOOK_WATER) ? vec3(0.0) : SURFACE_SAMPLE(emissive_tex, s).rgb * s.emissive.rgb;
  vec3 light = direct + ambient + emitted;
  // Fog drawn through a volume afterwards is left to that.
  return vec4(frame.fog.z > 0.5 ? light : fogged(light, s.world), base.a);
}
