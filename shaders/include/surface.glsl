// A glTF metallic-roughness material, or cloth, skin, hair or an eye as
// `looks.glsl` shades them, lit by the sun and the sky: GGX
// specular with Smith shadowing and Schlick's Fresnel and Lambert diffuse
// from the sun; from the sky, its irradiance for diffuse and, for
// specular, the sky along the reflection blurred toward that irradiance as
// roughness grows, weighted by an analytic fit of the split-sum
// environment BRDF, occluded by what the light probes see along the
// reflection, or, where rays are traced and the surface is smooth, what its
// reflection meets; light from all round from the probes, or where rays
// are traced a ray a pixel; emission; then fog, in linear light, unless a
// fog volume draws it afterwards. Normal maps are applied in a frame made from
// how position and texture coordinates change across the screen, so
// meshes need no tangents. The sun's light is shadowed by three cascaded
// shadow maps, each filtered over nine texels. Point lights add their own
// light, unshadowed, read from the cluster the point falls in.
//
// Include after frame.glsl, sky.glsl, fog.glsl, gi.glsl and lights.glsl.
// Textures are read with the gradients the surface carries; define
// SURFACE_IMPLICIT_LOD first to let a fragment shader's own derivatives
// pick their level instead. Define LAYERED for virtual meshes, whose base
// colour, metal-roughness and normal textures are a layer each of arrays
// they all share, the layer in their look's x, white below 0.

#define SUN_SHADOW_SURFACES
#include "sun_shadow.glsl"
#include "weather.glsl"
#include "season.glsl"
#include "water_flow.glsl"
// How rough what moves is up to where it mirrors what's round it, and
// from where it no longer does.
const float MIRROR_TO = 0.05;
const float MIRROR_NOT = 0.15;
// How rough brushed metal looks turning, as a wheel does.
const float SPUN_ROUGH = 0.6;
// How much of the sun the leaves round a leaf leave it, where no shadow map
// reaches it.
const float LEAF_SUNLIT = 0.5;

#ifdef RAY_QUERY
#include "reflections.glsl"
// Rays a pixel of what moves sends out each frame for the light round it.
const int MOVED_RAYS = 6;
// And those what's pale and still does.
const int PALE_RAYS = 4;
// And what something moving stands over, whose shade is new each frame,
// or what has only now come into view and has no frames before to settle it.
const int SHADED_RAYS = 3;
// Or that many where it's pale, as snow, which shows every one missed.
const int PALE_SHADED_RAYS = 6;
// And a glossy one takes for its reflection, where that's of what moves.
const int REFLECTED_RAYS = 5;

// Whether a ray of either pixel sharing this one's quad beside it `met`
// something. Called where every pixel is, never within a branch.
bool beside_met(bool met) {
  float own = met ? 1.0 : 0.0;
  vec2 beside = own + vec2(dFdxFine(own), dFdyFine(own)) * (1.0 - 2.0 * vec2(ivec2(gl_FragCoord.xy) & 1));
  return max(beside.x, beside.y) > 0.5;
}

// The mean of `c` over this pixel and the two sharing its quad beside it
// that face as `n` does. Called where every pixel is, as `beside_met`.
vec3 beside_mean(vec3 c, vec3 n) {
  vec2 toward = 1.0 - 2.0 * vec2(ivec2(gl_FragCoord.xy) & 1);
  vec3 across = dFdxFine(c) * toward.x;
  vec3 down = dFdyFine(c) * toward.y;
  vec3 bent = fwidthFine(n);
  return dot(bent, bent) < 0.1 ? c + (across + down) / 3.0 : c;
}

// How rough a surface is from where what it reflects is too blurred and too
// little to need a ray, to where none gets one, and how much of the light
// it reflects at most then, to where it always gets one.
const float DULL_FROM = 0.42;
const float DULL_TO = 0.6;
const float DULL_SHARE = 0.07;
const float BRIGHT_SHARE = 0.16;
// How far off leaves stop sending a ray out for the light close round
// them, in metres, from where they begin to, and how much of that light
// the leaves round them leave.
const float LEAF_RAYS_NEAR = 40.0;
const float LEAF_RAYS_FAR = 80.0;
const float LEAF_SHELTER = 0.7;
// Rays a pixel sends out each frame for what it reflects: more than one,
// each lit by the probes where it lands, for what no blend of frames can
// settle, as water never still.
#ifndef MIRROR_RAYS
#define MIRROR_RAYS 1
#endif
#endif
// Last frame as anti-aliasing kept it: its colour, and in alpha one less
// its depth.
layout(set = 0, binding = 15) uniform sampler2D last_frame;
#ifndef RAY_QUERY
// The reflection probes' captures: six faces a probe across, a probe a
// row, each face `REFLECTION_FACE` texels square.
layout(set = 0, binding = 16) uniform sampler2D reflection_faces;
const float REFLECTION_FACE = 128.0;
#endif

#ifdef LAYERED
layout(set = 1, binding = 0) uniform sampler2DArray base_tex;
layout(set = 1, binding = 1) uniform sampler2DArray metal_rough_tex;
layout(set = 1, binding = 2) uniform sampler2DArray normal_tex;
#else
layout(set = 1, binding = 0) uniform sampler2D base_tex;
layout(set = 1, binding = 1) uniform sampler2D metal_rough_tex;
layout(set = 1, binding = 2) uniform sampler2D normal_tex;
#endif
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
#define SURFACE_SAMPLE_2D(tex, s) texture(tex, (s).uv)
#define SURFACE_SAMPLE_LAYER(tex, s) texture(tex, vec3((s).uv, max((s).look.x, 0.0)))
#else
#define SURFACE_SAMPLE_2D(tex, s) textureGrad(tex, (s).uv, (s).uv_dx, (s).uv_dy)
#define SURFACE_SAMPLE_LAYER(tex, s) textureGrad(tex, vec3((s).uv, max((s).look.x, 0.0)), (s).uv_dx, (s).uv_dy)
#endif
// A layer is read even for a surface with none, so derivatives stay
// defined across a quad, and white taken instead.
#ifdef LAYERED
#define SURFACE_SAMPLE(tex, s) ((s).look.x < 0.0 ? vec4(1.0) : SURFACE_SAMPLE_LAYER(tex, s))
#else
#define SURFACE_SAMPLE(tex, s) SURFACE_SAMPLE_2D(tex, s)
#endif

const float PI = 3.14159265;

#include "looks.glsl"
#include "interior.glsl"

// The directions the texture coordinates' u and v run across `s` in the
// world, about normal `n`, from how both change across the screen.
void uv_frame(Surface s, vec3 n, out vec3 t, out vec3 b) {
  vec3 dp2perp = cross(s.world_dy, n);
  vec3 dp1perp = cross(n, s.world_dx);
  t = dp2perp * s.uv_dx.x + dp1perp * s.uv_dy.x;
  b = dp2perp * s.uv_dx.y + dp1perp * s.uv_dy.y;
}

vec3 mapped_normal(Surface s, vec3 n) {
  vec3 t;
  vec3 b;
  uv_frame(s, n, t, b);
  float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
  vec3 m = SURFACE_SAMPLE(normal_tex, s).xyz * 2.0 - 1.0;
  m.xy *= s.params.z;
  return normalize(mat3(t * scale, b * scale, n) * m);
}

#include "brdf.glsl"
#ifdef LAYERED
#include "ground.glsl"
#include "worn.glsl"
#endif

// A surface's material where it's being shaded: what it is (a `LOOK_`
// kind), its colour, metallic, roughness and normal reflectance, cloth's
// sheen, the parameters of its kind, the normal before its normal map
// for skin's light to bleed along, and the way a hair strand runs or a
// leaf's own face, toward the eye.
struct Material {
  float kind;
  vec3 base;
  float metallic;
  float rough;
  vec3 f0;
  vec4 sheen;
  vec4 look;
  vec3 smooth_n;
  vec3 strand;
};

// What `m` facing `n` sends toward `v` of the light arriving from `l`,
// its cosine applied.
vec3 material_light(Material m, vec3 n, vec3 v, vec3 l) {
  if (look_is(m.kind, LOOK_HAIR)) {
    return hair_light(m.base, m.look.x, m.look.y, m.strand, v, l);
  }
  vec3 h = normalize(l + v);
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  vec3 fresnel = m.f0 + (1.0 - m.f0) * pow(1.0 - max(dot(v, h), 0.0), 5.0);
  vec3 specular = ggx(max(dot(n, h), 0.0), m.rough * m.rough) * smith(nv, nl, m.rough) * fresnel /
    (4.0 * nv * max(nl, 1e-4));
  vec3 diffuse = (1.0 - fresnel) * (1.0 - m.metallic) * m.base / PI;
  if (look_is(m.kind, LOOK_SKIN)) {
    return specular * nl + diffuse * skin_wrap(n, m.smooth_n, l, m.look.rgb);
  }
  vec3 through = look_is(m.kind, LOOK_LEAF) ? leaf_through(m.base, m.strand, v, l) : vec3(0.0);
  return ((diffuse + specular) * sheen_scaling(m.sheen, nv, nl) + sheen_lobe(m.sheen, n, v, l)) * nl + through;
}

// The light of one point light reaching `world` on `m`, facing `n`, seen
// along `v`: falling off with the square of the distance, and smoothly to
// nothing at the light's range.
vec3 point_light(PointLight light, vec3 world, vec3 n, vec3 v, Material m) {
  vec3 to_light = light.pos_range.xyz - world;
  float d2 = dot(to_light, to_light);
  float range = light.pos_range.w;
  float fade = clamp(1.0 - (d2 * d2) / (range * range * range * range), 0.0, 1.0);
  float falloff = fade * fade / (d2 + 1.0);
  if (falloff <= 0.0) {
    return vec3(0.0);
  }
  vec3 l = to_light * inversesqrt(d2);
  return material_light(m, n, v, l) * light.color.rgb * falloff;
}

// Whether what's at `world` wasn't in view last frame, something nearer
// having stood before it or it lying off the screen's edge.
bool just_uncovered(vec3 world) {
  if (frame.trace.w < 0.5) {
    return false;
  }
  float near = frame.screen.z;
  float far = frame.screen.w;
  vec4 clip = frame.prev_view_proj * vec4(world, 1.0);
  vec2 uv = vec2(clip.x / clip.w * 0.5 + 0.5, 0.5 - clip.y / clip.w * 0.5);
  if (clip.w <= near || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
    return true;
  }
  // The farthest round it, or the edge of every leaf would count.
  vec4 there = textureGather(last_frame, uv, 3);
  float d = 1.0 - min(min(there.x, there.y), min(there.z, there.w));
  float drawn = near * far / max(far - d * (far - near), 1e-6);
  return drawn < clip.w * 0.97 - 0.05;
}

#ifndef RAY_QUERY
// Each captured face's forward and up, as the light probes' faces have
// them.
const vec3 REFLECT_FORWARD[6] = vec3[6](
  vec3(1.0, 0.0, 0.0), vec3(-1.0, 0.0, 0.0), vec3(0.0, 1.0, 0.0),
  vec3(0.0, -1.0, 0.0), vec3(0.0, 0.0, 1.0), vec3(0.0, 0.0, -1.0)
);
const vec3 REFLECT_UP[6] = vec3[6](
  vec3(0.0, 1.0, 0.0), vec3(0.0, 1.0, 0.0), vec3(0.0, 0.0, -1.0),
  vec3(0.0, 0.0, 1.0), vec3(0.0, 1.0, 0.0), vec3(0.0, 1.0, 0.0)
);

// What reflection probe `i` saw along `d` from where it was captured.
vec3 reflection_seen(int i, vec3 d) {
  vec3 a = abs(d);
  int face = a.x >= a.y && a.x >= a.z ? (d.x > 0.0 ? 0 : 1) : (a.y >= a.z ? (d.y > 0.0 ? 2 : 3) : (d.z > 0.0 ? 4 : 5));
  vec3 forward = REFLECT_FORWARD[face];
  vec3 right = normalize(cross(forward, REFLECT_UP[face]));
  vec3 up = cross(right, forward);
  float depth = dot(d, forward);
  vec2 xy = vec2(dot(d, right), dot(d, up)) / depth;
  // Half a texel in from the face's edges, so its neighbour doesn't bleed
  // in.
  vec2 uv = clamp(vec2(xy.x * 0.5 + 0.5, 0.5 - xy.y * 0.5), vec2(0.5 / REFLECTION_FACE), vec2(1.0 - 0.5 / REFLECTION_FACE));
  vec2 size = vec2(textureSize(reflection_faces, 0));
  vec2 at = (vec2(float(face), float(i)) + uv) * REFLECTION_FACE / size;
  return textureLod(reflection_faces, at, 0.0).rgb;
}

// What the reflection probe whose box holds `world` sees along `dir`,
// the direction bent to where it leaves the box so what the probe saw of
// the box's walls lines up with them, blurred as roughness `rough` blurs
// a reflection by four looks spread round it; in alpha 1, or 0 where no
// captured box holds the point.
vec4 reflection_probe(vec3 world, vec3 dir, float rough) {
  for (int i = 0; i < 4; i++) {
    vec3 lo = frame.reflect_lo[i].xyz;
    vec3 hi = frame.reflect_hi[i].xyz;
    if (frame.reflect_lo[i].w < 0.5 || any(lessThan(world, lo)) || any(greaterThan(world, hi))) {
      continue;
    }
    vec3 up = abs(dir.y) < 0.999 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
    vec3 side = normalize(cross(up, dir));
    vec3 across = cross(dir, side);
    float spread = rough * rough;
    vec3 sum = vec3(0.0);
    for (int k = 0; k < 4; k++) {
      vec2 o = vec2(k == 0 ? 1.0 : (k == 1 ? -1.0 : 0.0), k == 2 ? 1.0 : (k == 3 ? -1.0 : 0.0));
      vec3 d = normalize(dir + (side * o.x + across * o.y) * spread);
      vec3 far_side = mix(lo, hi, step(vec3(0.0), d));
      vec3 t = (far_side - world) / (d + vec3(1e-6));
      float leave = min(t.x, min(t.y, t.z));
      vec3 met = world + d * max(leave, 0.0);
      sum += reflection_seen(i, normalize(met - frame.reflect_at[i].xyz));
    }
    return vec4(sum * 0.25, 1.0);
  }
  return vec4(0.0);
}

// What a ray from `world` along `dir` meets that was on screen last frame,
// marched through last frame's depth as last frame's camera saw it, in
// steps growing with distance: its colour, and in alpha how much it
// counts, fading toward the screen's edges and with distance; 0 where it
// meets nothing on screen.
vec4 screen_reflection(vec3 world, vec3 dir) {
  float near = frame.screen.z;
  float far = frame.screen.w;
  float t = 0.1;
  float step = 0.1;
  for (int i = 0; i < 48; i++) {
    vec3 p = world + dir * t;
    vec4 clip = frame.prev_view_proj * vec4(p, 1.0);
    if (clip.w <= near) {
      return vec4(0.0);
    }
    vec2 uv = vec2(clip.x / clip.w * 0.5 + 0.5, 0.5 - clip.y / clip.w * 0.5);
    if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
      return vec4(0.0);
    }
    vec4 there = textureLod(last_frame, uv, 0.0);
    // The distance along the view to what was drawn there.
    float d = 1.0 - there.a;
    float drawn = near * far / max(far - d * (far - near), 1e-6);
    float behind = clip.w - drawn;
    // Past a surface by no more than the step's length: met it.
    if (d < 0.9999 && behind > 0.0 && behind < max(step * 1.5, 0.05 * clip.w)) {
      vec2 edge = min(uv, 1.0 - uv);
      float fade = smoothstep(0.0, 0.08, min(edge.x, edge.y)) * (1.0 - float(i) / 48.0);
      return vec4(there.rgb, fade);
    }
    step *= 1.12;
    t += step;
  }
  return vec4(0.0);
}
#endif

// A copy's `params.w` holds whether it has a normal texture, 0 or 1,
// twice the cutoff below which its base colour's alpha leaves no surface,
// in 255ths, 0 where alpha cuts nothing, and 1024 more when it moved
// since last frame, and 2048 more when it goes about, moving or not.
bool surface_has_normal(vec4 params) {
  return mod(params.w, 2.0) > 0.5;
}

float surface_cutoff(vec4 params) {
  return mod(floor(params.w * 0.5), 256.0) / 255.0;
}

bool surface_roams(vec4 params) {
  return params.w >= 2047.5;
}

// What a surface at `world` reflects along `reflected` with roughness
// `rough`, facing the eye by `nv`, untraced: the sky without the sun's
// disk, whose light the sun's own specular already gives, as much of it
// as the probes see along the reflection against the open sky, shaped by
// Lagarde and de Rousiers' specular occlusion so a rough surface's broad
// lobe is occluded more evenly than a smooth one's.
vec3 probed_reflection(vec3 world, vec3 reflected, float rough, float nv) {
  vec3 env = mix(sky_light_rough(reflected, rough), sky_irradiance(reflected), rough * rough);
  if (frame.gi_grid.w != 0) {
    vec3 open_sky = sky_irradiance(reflected);
    vec3 seen = probes_light(world, reflected, open_sky);
    const vec3 weight = vec3(0.2126, 0.7152, 0.0722);
    float visible = clamp(dot(seen, weight) / max(dot(open_sky, weight), 1e-6), 0.0, 1.0);
    float occlusion = clamp(pow(nv + visible, exp2(-16.0 * rough - 1.0)) - 1.0 + visible, 0.0, 1.0);
    env *= occlusion;
  }
  return env;
}

// Rays up a pixel sends to tell how much of what falls reaches it: one
// alone would have snow there or not by turns, in specks. And how many
// where those don't agree, as under eaves and boughs.
const int SKY_RAYS = 3;
const int SKY_RAYS_PARTED = 8;

// Whether what falls from the sky reaches `world`, on a surface facing
// `face`, 0 or 1 this frame: a ray up, within what wind drives snow and
// rain aslant, a different one each frame and pixel. Always where no rays
// are traced. What goes about keeps nothing off what stands, being gone
// before it could: only what `roams` itself is under its own roof.
// `ray` tells apart those of a pixel that sends several.
float under_sky(vec3 world, vec3 face, vec2 pixel, bool roams, int ray) {
#ifdef RAY_QUERY
  const uint STANDS = 0x04u;
  vec2 u = fract(pixel_noise(pixel, frame.trace.y, 1) + float(ray) * vec2(0.7548777, 0.5698403));
  float turn = 6.2831853 * u.x;
  float lean = 0.42 * sqrt(u.y);
  vec3 way = normalize(vec3(cos(turn) * lean, 1.0, sin(turn) * lean));
  // Leaves and needles let it by, some of it now and all of it in the end.
  rayQueryEXT q;
  // Seen from afar it may be drawn a little under the full detail traced:
  // the ray leaves from over that, or ground would shelter itself.
  vec3 from = off_surface(world, face) + vec3(0.0, clear_of_detail(world), 0.0);
  rayQueryInitializeEXT(q, scene, gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsCullNoOpaqueEXT, roams ? 0xFFu : STANDS, from, 0.02, way, 60.0);
  while (rayQueryProceedEXT(q)) {
  }
  return rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT ? 1.0 : 0.0;
#else
  return 1.0;
#endif
}

// The light leaving `s` toward the eye, fogged, with its base color's
// alpha.
vec4 shade_surface(Surface s) {
  vec4 base = SURFACE_SAMPLE(base_tex, s) * s.base;
  vec3 mr = SURFACE_SAMPLE(metal_rough_tex, s).rgb;
  float metallic = clamp(s.params.x * mr.b, 0.0, 1.0);
  float rough = clamp(s.params.y * mr.g, 0.04, 1.0);
  // Before any rain on it.
  float dry_rough = rough;
  vec3 geometric = normalize(s.normal);
  // The triangle's own facing, on the smooth normal's side: rays leave
  // from its plane, and one drawn above the smooth normal but under the
  // triangle, as on anything curved, would meet its neighbour at once.
  vec3 across = cross(s.world_dx, s.world_dy);
  vec3 face = dot(across, across) > 1e-20 ? normalize(across) : geometric;
  face = dot(face, geometric) < 0.0 ? -face : face;
  vec3 n = geometric;
  if (surface_has_normal(s.params)) {
    n = mapped_normal(s, n);
  }
  float kind = s.emissive.w;
  bool fresh = !surface_roams(s.params) && !look_is(kind, LOOK_LEAF) && just_uncovered(s.world);
  if (look_is(kind, LOOK_LEAF)) {
    base.rgb = leaf_season(base.rgb, s.look, s.uv, s.world);
  }
#ifdef LAYERED
  if (look_is(kind, LOOK_GROUND)) {
    ground_surface(s, geometric, base.rgb, n, rough);
    base.rgb = green_season(base.rgb, s.world);
    base.a = 1.0;
    metallic = 0.0;
  }
  if (look_is(kind, LOOK_CRAG)) {
    crag_surface(s, geometric, base.rgb, n);
    base.rgb = green_season(base.rgb, s.world);
  }
  if (look_is(kind, LOOK_WORN)) {
    worn_surface(s, geometric, base.rgb, n, rough);
    base.a = 1.0;
    metallic = 0.0;
  }
#endif
  // Cloth's sheen, its color and roughness; none on anything else.
  vec4 sheen = vec4(0.0);
  if (look_is(kind, LOOK_CLOTH)) {
    sheen = s.look * SURFACE_SAMPLE_2D(sheen_tex, s);
  }
  vec3 emitted = look_is(kind, LOOK_WATER) || look_is(kind, LOOK_GROUND) || look_is(kind, LOOK_CRAG) || look_is(kind, LOOK_WORN) ? vec3(0.0) : SURFACE_SAMPLE_2D(emissive_tex, s).rgb * s.emissive.rgb;
#ifdef SURFACE_IMPLICIT_LOD
  // A pixel shaded only for its neighbours' derivatives is never seen, and
  // small triangles as leaves have more of those than of their own: they
  // send out no rays, every texture that needs them read by now.
  if (gl_HelperInvocation) {
    return vec4(0.0);
  }
#endif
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
    // Bark drinks it in: no puddle stands on a bough.
    bool bark = look_is(kind, LOOK_PLAIN) && s.look.w > 0.0;
    bool ground = look_is(kind, LOOK_GROUND) || look_is(kind, LOOK_WORN);
    float away = length(s.world - frame.eye.xyz);
    // Leaves, whichever side is seen, hold what falls on them.
    bool leafy = look_is(kind, LOOK_LEAF);
    bool fallen = leafy && leaf_fallen(s.look, s.uv);
    float up = fallen ? 0.06 + 0.52 * abs(geometric.y) : (leafy ? 0.27 + 0.66 * abs(geometric.y) : geometric.y);
    // Driven snow sticks to the side of a trunk the wind's on.
    if (bark) {
      up += 0.55 * max(-dot(geometric.xz, normalize(frame.wind.xy + vec2(1e-4))), 0.0) * weather_noise(vec2(s.world.x + s.world.z, s.world.y) * 1.3);
    }
    // Nothing falls on what's under a roof or a bridge.
    // What drives about in the rain is as wet under a tree as it came.
    float open = 1.0;
    bool roams = surface_roams(s.params);
    bool snowy = snow_lies(s.world) > 0.0;
    if (!leafy && up > 0.4 && (snowy || (frame.weather.y > 0.0 && !roams))) {
      int rays = snowy ? (roams ? SKY_RAYS_PARTED : SKY_RAYS) : 1;
      open = 0.0;
      for (int i = 0; i < rays; i++) {
        if (rays == SKY_RAYS && i == SKY_RAYS - 1 && open > 0.5 && open < float(i) - 0.5) {
          rays = SKY_RAYS_PARTED;
        }
        open += under_sky(s.world, face, s.pixel, roams, i);
      }
      open /= float(rays);
    }
    // Ground laid over the world holds how much has gathered on it in its
    // second coordinate, at the edges of roads.
    bool laid = look_is(kind, LOOK_WORN) && (int(0.5 - s.params.x) & 4) != 0;
    if (ground && geometric.y > 0.8) {
      vec4 leaves = litter(s.world.xz, away, laid ? 0.9 * clamp(s.uv.y, 0.0, 1.0) : 0.0);
      // Wheels and feet sweep them to the edges.
      leaves.a *= laid ? mix(0.16, 1.0, clamp(s.uv.y, 0.0, 1.0)) : 1.0;
      leaves.a *= smoothstep(0.8, 0.95, geometric.y) * step(frame.weather.w + 0.15, s.world.y);
      base.rgb = mix(base.rgb, leaves.rgb, leaves.a);
      rough = mix(rough, 0.8, leaves.a);
      if (look_is(kind, LOOK_GROUND)) {
        base.rgb = flowers(base.rgb, s.world.xz, away);
      }
    }
    vec3 wetted = base.rgb;
    wet_surface(s.world, geometric, n, wetted, rough, metallic, (bark ? 0.3 : rain_film(kind)) * (roams ? 1.0 : mix(0.45, 1.0, open)));
    base.rgb = wetted;
    // Wheels and feet leave little of it on roads and paving, but at their
    // edges; it slides off glass, and nobody stands still long enough.
    float clings = fallen ? 0.6 : 1.0;
    if (look_is(kind, LOOK_WORN) && !laid && geometric.y < 0.5 && (int(0.5 - s.params.x) & 1) != 0) {
      // It drifts up against the foot of a wall.
      float over_ground = (1.0 - s.uv.y) * 2.0;
      float along = dot(s.world, normalize(vec3(-geometric.z, 0.0, geometric.x) + vec3(1e-5)));
      float drifted = 0.04 + 0.34 * weather_noise(vec2(along * 0.7, 3.0)) * weather_noise(vec2(along * 2.3, 9.0));
      up = max(up, smoothstep(drifted + 0.02, drifted - 0.03, over_ground));
    }
    if (laid) {
      bool paved = (int(0.5 - s.params.x) & 8) != 0;
      float trodden = weather_noise(TURN * s.world.xz * 0.9 + 77.0) * 0.6 + weather_noise(TURN * s.world.xz * 4.3) * 0.4;
      clings = mix(paved ? 0.62 : 0.34, 1.0, clamp(s.uv.y * 1.1, 0.0, 1.0)) * (0.7 + 0.5 * trodden);
    } else if (look_is(kind, LOOK_CLOTH)) {
      clings = 0.3;
    } else if (look_is(kind, LOOK_SKIN) || look_is(kind, LOOK_HAIR) || look_is(kind, LOOK_EYE) || look_is(kind, LOOK_WINDOW)) {
      clings = 0.0;
    }
    if (step(frame.weather.w + 0.05, s.world.y) > 0.0) {
      snow_surface(s.world, geometric, up, open, clings, n, base.rgb, rough, metallic);
    }
  }
  // Seen from the camera, or from the probe a capture is of.
  vec3 seen_from = frame.light_info.y != 0u ? frame.gi_params.yzw : frame.eye.xyz;
  vec3 v = normalize(seen_from - s.world);
  vec3 l = normalize(-frame.light_dir.xyz);
  vec3 strand = vec3(0.0);
  if (look_is(kind, LOOK_HAIR) || look_is(kind, LOOK_EYE)) {
    vec3 t;
    vec3 b;
    uv_frame(s, geometric, t, b);
    t = normalize(t - geometric * dot(geometric, t));
    b = normalize(b - geometric * dot(geometric, b));
    strand = b;
    if (look_is(kind, LOOK_EYE)) {
      vec3 eye_color;
      eye_surface(s.uv, t, b, n, v, base.rgb, s.look, eye_color, rough);
      base.rgb = eye_color;
      metallic = 0.0;
    }
  }
  if (look_is(kind, LOOK_LEAF)) {
    strand = dot(face, v) < 0.0 ? -face : face;
  }
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  vec3 f0 = mix(vec3(0.04), base.rgb, metallic);
  // A wheel's spokes turn by more than a mirror's width within a pixel and
  // a frame: as rough as the normals it spans are spread, they don't
  // sparkle, and brushed metal, turning, smears what it reflects.
  if (surface_roams(s.params) && metallic > 0.9) {
    if (dry_rough > MIRROR_NOT) {
      rough = max(rough, SPUN_ROUGH);
    } else {
      vec3 across = dFdxFine(n);
      vec3 down = dFdyFine(n);
      float spread = min(0.5 * (dot(across, across) + dot(down, down)), 0.18);
      float alpha = rough * rough;
      // No rougher than what still sends rays, or it'd flash between the two.
      rough = max(rough, min(sqrt(sqrt(alpha * alpha + spread)), 0.2));
    }
  }
  Material m = Material(kind, base.rgb, metallic, rough, f0, sheen, s.look, geometric, strand);
  // Hair, skin and leaves pass light through where a plain surface turns
  // away;
  // their shadows are looked up as though they faced the sun.
  float shadow_nl = look_is(kind, LOOK_HAIR) || look_is(kind, LOOK_SKIN) || look_is(kind, LOOK_LEAF) ? 1.0 : nl;
  // One facing away from the sun gets none of it, whatever's in the way.
  vec3 direct = shadow_nl > 0.0 ? material_light(m, n, v, l) * frame.light_color.rgb * sunlight(s.world, geometric, shadow_nl, look_is(kind, LOOK_LEAF) ? LEAF_SUNLIT : 1.0) : vec3(0.0);
  // Karis's fit of the split-sum environment BRDF.
  vec4 rr = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
  float a004 = min(rr.x * rr.x, exp2(-9.28 * nv)) * rr.x + rr.y;
  vec2 env_brdf = vec2(-1.04, 1.04) * a004 + rr.zw;
  // What the surface reflects of its surroundings is taken off what it
  // scatters diffusely, as the sun's light has it.
  vec3 reflected_share = f0 * env_brdf.x + env_brdf.y;
  vec3 reflected = reflect(-v, n);
  // Light from all round: the probes' where they're on and captured, the
  // sky's otherwise.
  vec3 around = sky_irradiance(n);
  Held held = Held(vec4(0.0), vec3(0.0), vec3(0.0), vec3(0.0));
  if (frame.gi_grid.w != 0) {
    held = probes_held(s.world, n);
    around = held_light(held, n, around);
  }
#ifdef RAY_QUERY
  // Where rays are traced, what a surface reflects is what's there,
  // however rough: the sky's estimate below can't tell a street walled
  // off at its end from one open to the horizon.
  // Each ray is held to a few times the light the probes or sky already
  // give here, whatever the hour: a ray far brighter than all round it,
  // one that happened on a lamp, is noise no blend of frames can settle.
  float typical = max(max(around.r, max(around.g, around.b)), 0.002);
  // What moved gets too little history to settle a glossy ray: unless
  // it's near a mirror, the sky and probes give its reflection. So they do
  // a leaf's, too dull and small for what it reflects to be made out.
  // What's drawn of a virtual mesh may lie a pixel or so either side of the
  // full detail traced: rays leave from that far out, as the sun's do, or
  // those from a wall drawn just behind itself would all meet its back.
  vec3 leaves = s.world + face * clear_of_detail(s.world);
  // Whether something that moves is close round here, or it's only now come
  // into view, and how much of what's round is left by what's close.
  bool near_moving = false;
  float closed = 1.0;
  Lobes lobes = lobes_of(held);
  if (frame.gi_grid.w != 0 && frame.quality.w > 0.5) {
    // What's really close round this pixel: a ray a frame, the probes
    // lighting what it meets; beyond a few metres, the probes alone.
    // What moves has too little history to settle one ray a frame, and
    // shows it as a sparkle: it takes several, spread evenly.
    // So does what's pale, whose light is mostly this.
    bool pale = dot(base.rgb, vec3(0.2126, 0.7152, 0.0722)) > 0.42;
    int rays = surface_roams(s.params) ? MOVED_RAYS : (pale ? PALE_RAYS : 1);
    // Fewer the less light is asked for.
    rays = frame.quality.w < 1.5 ? 1 : (frame.quality.w < 2.5 ? (rays + 1) / 2 : rays);
    vec2 u = pixel_noise(s.pixel, frame.trace.y, 0);
    float open_light = dot(around, vec3(0.2126, 0.7152, 0.0722));
    // A tree far off has leaves smaller than a pixel: those round each
    // take what they do of its light on average, without a ray to say.
    bool leafy = look_is(kind, LOOK_LEAF);
    float far_off = leafy ? smoothstep(LEAF_RAYS_NEAR, LEAF_RAYS_FAR, length(s.world - frame.eye.xyz)) : 0.0;
    rays = far_off > 0.0 && pixel_noise(s.pixel, frame.trace.y, 1).x < far_off ? 0 : rays;
    vec3 sheltered = around * LEAF_SHELTER;
    around = vec3(0.0);
    traced_moved = false;
    if (rays > 0) {
      around = ray_clamped(traced_diffuse_near(leaves, face, n, u, lobes), typical * 4.0);
    }
    // More where a ray of the pixels beside it met something moving. Its
    // own can't say: asked for more only when dark, it'd come out too light.
    near_moving = (beside_met(traced_moved) || fresh) && rays > 0;
    float most = near_moving ? 1.5 : 4.0;
    if (near_moving && frame.quality.w > 1.5) {
      rays = max(rays, pale ? PALE_SHADED_RAYS : SHADED_RAYS);
    }
    for (int i = 1; i < rays; i++) {
      vec2 at = fract(u + float(i) * vec2(0.7548777, 0.5698403));
      around += ray_clamped(traced_diffuse_near(leaves, face, n, at, lobes), typical * most);
    }
    around = rays > 0 ? around / float(rays) : sheltered;
    vec3 evened = beside_mean(around, n);
    around = near_moving && !surface_roams(s.params) ? evened : around;
    // The leaves round a leaf shade what it reflects as they do the rest,
    // and so does what's close to a dull surface.
    closed = min(dot(around, vec3(0.2126, 0.7152, 0.0722)) / max(open_light, 1e-6), 1.0);
  }
  vec3 env;
  traced_moved = false;
  // A dull surface, as a dry wall or road, reflects a few hundredths of
  // what's round it, blurred past telling apart: the probes' light along a
  // way its lobe goes does for that, shaded as the rest of it is. Between
  // the two each pixel takes one or the other, more often the nearer.
  float shares = max(reflected_share.r, max(reflected_share.g, reflected_share.b));
  float dullness = smoothstep(DULL_FROM, DULL_TO, rough) * (1.0 - smoothstep(DULL_SHARE, BRIGHT_SHARE, shares));
  bool dull = frame.gi_grid.w != 0 && frame.quality.w > 0.5 && dullness > pixel_noise(s.pixel, frame.trace.y, 1).y;
  bool moved = surface_roams(s.params);
  bool untraced = rough > frame.quality.y || ((moved || look_is(kind, LOOK_LEAF)) && rough > 0.2);
  dull = dull && !untraced;
  // Wet paint going by would show every gap between leaves with a light
  // behind it as a dot flashing past: what isn't quite a mirror is given
  // its reflection untraced, the more the less it is one.
  float smeared = moved && !untraced ? smoothstep(MIRROR_TO, MIRROR_NOT, rough) : 0.0;
  bool metal = moved && metallic > 0.5 && frame.gi_grid.w != 0;
  vec3 below = vec3(0.0);
  if (dull || metal) {
    vec3 way = dull ? reflect(-v, ggx_visible_half(n, v, rough, pixel_noise(s.pixel, frame.trace.y, 0))) : reflected;
    below = lobes_along(lobes, dot(way, face) > 0.0 ? way : reflected);
  }
  vec3 smooth_env = vec3(0.0);
  if (untraced || smeared > 0.0) {
    smooth_env = probed_reflection(s.world, reflected, rough, nv);
    // That has nothing toward the ground, which paint shows most of all:
    // there it's what the probes see that way.
    smooth_env = metal ? mix(below, smooth_env, smoothstep(0.0, 0.5, reflected.y)) : smooth_env;
  }
  if (untraced || smeared >= 1.0) {
    env = smooth_env;
  } else if (dull) {
    env = below;
  } else {
    env = vec3(0.0);
    // And what's near a mirror takes several rays where it moves.
    // So does a wet road where something moving stands: seen afresh each
    // frame, it'd be a sparkle.
    bool glossy = near_moving && rough > 0.03 && rough < 0.2 && frame.quality.z > 0.5;
    int mirror_rays = moved ? max(MIRROR_RAYS, MOVED_RAYS) : (glossy ? max(MIRROR_RAYS, REFLECTED_RAYS) : MIRROR_RAYS);
    for (int i = 0; i < mirror_rays; i++) {
      env += ray_clamped(traced_reflection(leaves, face, n, v, rough, s.pixel, mirror_rays > 1 || frame.quality.z < 0.5, i),
        typical * (glossy ? 2.0 : mix(40.0, 3.0, smoothstep(0.05, 0.4, rough))));
    }
    env /= float(mirror_rays);
    env = mix(env, smooth_env, smeared);
  }
  // A still surface reflecting something that moved: its history, found
  // by its own depth, shows that thing where it was.
  // A rough one shows it only as a blur, which its history, held to the
  // colours round it, follows well enough: started afresh, it would be
  // one ray a pixel again, a sparkle all round whatever drives by.
  bool reflects_moving = traced_moved && !moved && rough < 0.2;
  if (dull || look_is(kind, LOOK_LEAF)) {
    env *= closed;
  }
#else
  vec3 env = probed_reflection(s.world, reflected, rough, nv);
  // Over that, what the reflection probe round it saw, however rough, and
  // on a smooth surface what it reflects that was on screen last frame;
  // not on the sea, whose own waves a march from them keeps meeting.
  if (frame.light_info.y == 0u && !look_is(kind, LOOK_SEA)) {
    vec4 boxed = reflection_probe(s.world, reflected, rough);
    env = mix(env, boxed.rgb, boxed.a);
    float share = 1.0 - smoothstep(0.35, 0.5, rough);
    if (share > 0.0 && frame.trace.w > 0.5) {
      vec4 seen_there = screen_reflection(s.world, reflected);
      env = mix(env, seen_there.rgb, seen_there.a * share);
    }
  }
#endif
  // The sheen's own share of the light from all round, broad as its lobe
  // is, over what it leaves of the layer beneath.
  if (frame.light_info.y != 0u) {
    env = vec3(0.0);
  }
  vec3 ambient = ((1.0 - metallic) * (1.0 - reflected_share) * base.rgb * around + env * reflected_share) *
    sheen_scaling(sheen, nv, nv) + sheen.rgb * sheen_albedo(nv, sheen.a) * around;
  if (look_is(kind, LOOK_HAIR)) {
    ambient = hair_around(base.rgb) * around;
  }
  // The point lights listed for this point's cluster.
  uvec2 tile = min(uvec2(s.pixel / frame.screen.xy * vec2(CLUSTERS_X, CLUSTERS_Y)), uvec2(CLUSTERS_X - 1u, CLUSTERS_Y - 1u));
  float depth = dot(s.world - frame.eye.xyz, frame.view_dir.xyz);
  uint cluster = (cluster_slice(depth) * CLUSTERS_Y + tile.y) * CLUSTERS_X + tile.x;
  uint listed = frame.light_info.x > 0u ? cluster_counts[cluster] : 0u;
  for (uint i = 0u; i < listed; i++) {
    direct += point_light(lights[cluster_lights[cluster * CLUSTER_LIGHTS + i]], s.world, n, v, m);
  }
  // A window shows the room behind it through what its glass doesn't
  // reflect.
  if (look_is(kind, LOOK_WINDOW)) {
    float through = 1.0 - (reflected_share.r + reflected_share.g + reflected_share.b) / 3.0;
    emitted += room_seen(s.world, geometric, -v, s.look) * through;
  }
  vec3 light = direct + ambient + emitted;
  // Anti-aliasing reads an alpha above 1 as a pixel whose history can't
  // be trusted, and leans on this frame.
  float alpha = base.a;
#ifdef RAY_QUERY
  if (reflects_moving && dot(reflected_share, vec3(1.0 / 3.0)) > 0.04) {
    alpha = 2.0;
  }
#endif
  // Fog drawn through a volume afterwards is left to that.
  return vec4(frame.fog.z > 0.5 ? light : fogged(light, s.world), alpha);
}
