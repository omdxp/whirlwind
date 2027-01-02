#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#endif
// variant: RAY_QUERY
// Running water seen from over it or from under it. From over it, what its
// surface doesn't reflect comes through from the bed, bent by the waves,
// lit by the light they gather and coloured by the water it crossed, so
// it's clear where it's shallow and green where it's deep. From under it,
// the world above shows through a round window overhead, and past that the
// surface mirrors the water. Foam lies over both.
layout(location = 0) in vec3 v_world;
layout(location = 1) in vec2 v_uv;

#include "frame.glsl"
#include "sky.glsl"
#include "fog.glsl"
#include "gi.glsl"
#include "lights.glsl"
#define SURFACE_IMPLICIT_LOD
// Its waves never stand still for a blend of frames to settle one ray.
#define MIRROR_RAYS 4
#include "surface.glsl"
#define RIVER_SET 2
#include "river.glsl"
#include "river_look.glsl"

layout(set = 0, binding = 12) uniform sampler3D cloud_detail;

layout(location = 0) out vec4 frag;

// The lace foam breaks into at `p`, carried by the flow `v`.
float foam_grain(vec2 p, vec2 v) {
  const float SPAN = 2.4;
  float sum = 0.0;
  for (int k = 0; k < 2; k++) {
    float ph = fract(river.time.x / SPAN + 0.5 * float(k));
    vec2 q = p - v * (ph - 0.5) * SPAN;
    vec3 g = texture(cloud_detail, vec3(q * 0.45, 0.3 + 0.37 * float(k))).rgb;
    vec3 fine = texture(cloud_detail, vec3(q * 1.7, 0.7)).rgb;
    float bubbles = texture(cloud_detail, vec3(q * 5.3, 0.2)).g;
    sum += (1.0 - abs(2.0 * ph - 1.0)) * (g.r * 0.32 + g.g * 0.18 + fine.r * 0.26 + bubbles * 0.24);
  }
  return sum;
}

// How near `p` is to where the bubbles round it meet, 1 at the film
// between two and 0 in the middle of one, the bubbles a unit across and
// slowly shifting.
float bubble_web(vec2 p) {
  vec2 cell = floor(p);
  vec2 in_cell = p - cell;
  float nearest = 8.0;
  float next = 8.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      vec2 off = vec2(x, y);
      uvec2 at = uvec2(ivec2(cell + off) + 65536);
      vec2 turn = 6.2832 * vec2(river_hash(uvec3(at, 3u)), river_hash(uvec3(at, 4u)));
      vec2 d = off + 0.5 + 0.38 * sin(turn + river.time.x * 0.8) - in_cell;
      float far = dot(d, d);
      if (far < nearest) {
        next = nearest;
        nearest = far;
      } else {
        next = min(next, far);
      }
    }
  }
  return 1.0 - clamp((sqrt(next) - sqrt(nearest)) * 1.6, 0.0, 1.0);
}

// Foam's bubbles seen from near, large ones with small between, carried
// by the flow `v` as its lace is.
float foam_web(vec2 p, vec2 v) {
  const float SPAN = 2.4;
  float sum = 0.0;
  for (int k = 0; k < 2; k++) {
    float ph = fract(river.time.x / SPAN + 0.5 * float(k));
    vec2 q = p - v * (ph - 0.5) * SPAN;
    q += 0.03 * sin(q.yx * 23.0 + vec2(0.0, 1.7));
    sum += (1.0 - abs(2.0 * ph - 1.0)) * (0.6 * bubble_web(q * 8.0) + 0.4 * bubble_web(q * 27.0 + 7.3));
  }
  return sum;
}

void main() {
  vec2 p = v_world.xz;
  vec2 uv = river_uv(p);
  bool simulated = all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)));
  bool ribbon = v_uv.x >= 0.0;
  // A lake the river comes to: still water, deep, that only wind stirs.
  bool lake = v_uv.x > 1.5;
  if (ribbon && simulated) {
    discard;
  }
  vec4 flow = vec4(0.0, 0.0, 0.0, river.time.z);
  vec4 water = vec4(0.0, 1.2, 0.0, 1.0);
  if (lake) {
    flow = vec4(0.0);
    water.y = 8.0;
  }
  if (simulated) {
    flow = texture(river_flow, uv);
    water = texture(river_water, uv);
    if (water.w < 0.05) {
      discard;
    }
  }
  // A boat's inside is dry.
  float in_hull = river_in_hull(p);
  if (in_hull > 0.0) {
    discard;
  }
  vec2 v = flow.zw;
  float speed = length(v);
  float away = length(v_world - frame.eye.xyz);
  // Livelier where it runs hard or has just broken, calm in the lee of
  // things.
  float lively = mix(0.22, 1.15, smoothstep(0.3, 2.3, speed)) + 0.5 * clamp(water.z, 0.0, 1.0);
  // Never the same all over: slack water beside quick, drawn out along the
  // current; and on a lake, lanes the wind has roughened between calm ones.
  vec2 down = speed > 0.05 ? v / speed : vec2(0.0, 1.0);
  vec2 lane = vec2(dot(p, vec2(-down.y, down.x)) / 5.0, dot(p - v * river.time.x * 0.25, down) / 21.0);
  if (lake) {
    lane = vec2(p.x * 0.8 + p.y * 0.6, p.y * 0.8 - p.x * 0.6) / vec2(310.0, 90.0);
  }
  float varied = 0.6 * river_noise(lane) + 0.4 * river_noise(lane * 2.7 + 5.3);
  lively *= lake ? mix(0.25, 1.9, smoothstep(0.3, 0.7, varied)) : mix(0.45, 1.5, varied);
  // Drops falling hard beat the small waves down, leaving their rings.
  lively *= 1.0 - 0.55 * clamp(river.patch_at.w, 0.0, 1.0);
  vec4 wide = river_ripples(p, v, 1.0, -1.0);
  vec4 fine = river_ripples(p.yx + 4.1, v.yx, 0.37, -1.0);
  vec2 slope = flow.xy + (wide.xy + fine.yx * 0.55) * lively;
  // Swells too long for the tile, that show once it's too fine to: turned
  // from it, so the two never line up.
  const mat2 TURNED = mat2(0.8253, 0.5646, -0.5646, 0.8253);
  float broad = smoothstep(20.0, 140.0, away);
  if (broad > 0.0) {
    vec2 swell = river_ripples(TURNED * p, TURNED * v, 4.3, -1.0).xy + 0.8 * river_ripples(TURNED * TURNED * p, TURNED * TURNED * v, 15.7, -1.0).xy;
    slope += swell * TURNED * lively * broad * 0.75;
  }
  // What the tile's smaller levels have blended away is roughness.
  float lost = 1.0 - exp2(-1.1 * max(textureQueryLod(river_tile, p / RIVER_TILE).y, 0.0));
  float spread = RIVER_SPREAD * lively * lively * lost;
  vec2 pu = river_patch_uv(p);
  vec2 rim = min(pu, 1.0 - pu);
  float near_patch = smoothstep(0.0, 0.08, min(rim.x, rim.y));
  if (near_patch > 0.0) {
    slope += texture(river_patch, pu).zw * near_patch;
  }
  // Rings past the patch, and past where rings can be told, a dull stir.
  float rain = river.patch_at.w;
  if (rain > 0.0) {
    float rings = (1.0 - near_patch) * (1.0 - smoothstep(18.0, 45.0, away));
    if (rings > 0.0) {
      slope += ripples(p, river.time.x) * rain * 1.3 * rings;
    }
    spread += 0.02 * rain * smoothstep(12.0, 45.0, away);
  }
  vec3 n = normalize(vec3(-slope.x, 1.0, -slope.y));
  float a = 0.045 * 0.045;
  float rough = min(sqrt(sqrt(a * a + spread)), 0.5);

  vec3 look = normalize(v_world - frame.eye.xyz);
  bool under = frame.eye.y < v_world.y && look.y > 0.0;
  // A wave's far side can't be seen: what faces away is a crest in front
  // of it, turned to face the camera a little.
  float facing = dot(n, under ? look : -look);
  if (!under) {
    n = normalize(n - look * (0.5 * (sqrt(facing * facing + 0.04) - facing)));
    // Light it would mirror from under the water comes off the next wave
    // instead, from low over it.
    vec3 off = reflect(look, n);
    float low = off.y - 0.06;
    off.y = 0.06 + 0.5 * (low + sqrt(low * low + 0.006));
    n = normalize(normalize(off) - look);
  }
  // Foam: a lace where it's thin, solid where it's thick, and a thin line
  // where the water laps what it meets.
  float foam = water.z;
  float lap = simulated ? (1.0 - smoothstep(0.015, 0.09, water.y)) * 0.25 : 0.0;
  lap += smoothstep(-0.07, 0.0, in_hull) * 0.3;
  float grain = smoothstep(0.3, 0.72, foam_grain(p, v));
  float thick_foam = clamp((foam + lap) * 0.85, 0.0, 1.0);
  float cover = smoothstep(0.0, 0.7, thick_foam * 1.1 + 1.35 * (grain - 1.0)) * mix(0.55, 0.92, thick_foam);

  // Near enough to tell its bubbles, it's a film drawn thin between them,
  // closing over only where it's thickest.
  float close = 1.0 - smoothstep(6.0, 22.0, away);
  if (cover > 0.01 && close > 0.0) {
    float web = foam_web(p, v);
    float film = smoothstep(1.2 - cover, 1.65 - cover, web);
    cover = mix(cover, cover * mix(0.1, 0.85, film), close);
    grain = mix(grain, grain * (0.2 + 0.6 * web), close);
  }

  vec3 sun_down = river_sun_down();
  vec3 sun = frame.light_color.rgb * max(-normalize(frame.light_dir.xyz).y, 0.0);
  float sunlit = sunlight(v_world, vec3(0.0, 1.0, 0.0), 1.0, 1.0);
  vec3 around = sky_irradiance(vec3(0.0, 1.0, 0.0));
  if (frame.gi_grid.w != 0) {
    around = probes_light(v_world, vec3(0.0, 1.0, 0.0), around);
  }

  if (under) {
    vec3 out_dir = refract(look, -n, 1.33);
    float cosine = max(dot(look, n), 0.0);
    float share = 1.0;
    vec3 above = vec3(0.0);
    if (dot(out_dir, out_dir) > 0.0) {
      float f = 0.02 + 0.98 * pow(1.0 - max(dot(out_dir, n), 0.0), 5.0);
      share = f;
#ifdef RAY_QUERY
      above = min(traced_light(v_world + vec3(0.0, 0.03, 0.0), out_dir), vec3(12.0));
#else
      above = sky_light_rough(out_dir, 0.1);
#endif
    }
    vec3 mirrored = RIVER_SCATTER * (sun * sunlit + around) * (0.9 + 0.7 * cosine);
    vec3 c = mix(above, mirrored, share);
    c = mix(c, (sun * sunlit * 0.35 + around * 0.5) * 0.8, cover * 0.8);
    frag = vec4(c, 1.0);
    return;
  }

  vec2 size = vec2(textureSize(river_behind, 0));
  vec2 here = gl_FragCoord.xy / size;
  float surface = 1.0 / gl_FragCoord.w;
  float straight = texelFetch(river_behind, ivec2(gl_FragCoord.xy), 0).a;
  float slant = max(dot(look, frame.view_dir.xyz), 0.05);
  float thick = max((straight - surface) / slant, 0.0);
  // Down through the surface, bent, to about the depth the bed lies at.
  vec3 into = refract(look, n, 1.0 / 1.33);
  float run = min(thick, simulated ? max(water.y, 0.05) / max(-into.y, 0.12) : 4.0);
  vec2 bent = river_screen(v_world + into * run);
  // Past the frame's edge there's nothing to see bent.
  vec2 margin = min(bent, 1.0 - bent);
  bent = mix(here, bent, smoothstep(0.0, 0.08, min(margin.x, margin.y)));
  vec4 seen = textureLod(river_behind, bent, 0.0);
  if (seen.a < surface + 0.01) {
    bent = here;
    seen = texelFetch(river_behind, ivec2(gl_FragCoord.xy), 0);
  }
  vec3 floor_at = river_point(bent, seen.a);
  float path = min(length(floor_at - v_world), 40.0);
  float below = clamp(river.region.w - floor_at.y, 0.0, 6.0);
  // The sun lights the water itself all the way down, so a shadow's edge
  // across it is as soft as the water is deep.
  float part = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * mod(frame.trace.y, 64.0), vec2(0.06711056, 0.00583715))));
  float lit_at = min(-log(1.0 - 0.95 * part) * 1.6, path * part);
  float inside = sun_reaches(mix(v_world, floor_at, clamp(lit_at / max(path, 1e-3), 0.0, 0.98)));
  vec3 body = RIVER_SCATTER * (sun * inside + around);
  // The bed is lit through the water: dimmed on the way down, gathered
  // into moving lines.
  // Waves bend neighbouring pixels' looks to places far apart on it: the
  // lines are read as blurred as that, or each would catch a bright point
  // of its own.
  vec2 apart = max(abs(dFdx(floor_at.xz)), abs(dFdy(floor_at.xz)));
  float texels = max(apart.x, apart.y) * float(textureSize(river_tile, 0).x) / RIVER_TILE;
  float lod = clamp(log2(max(max(away, 1.0) / 14.0, texels)), 0.0, 6.0);
  float gathered = mix(1.0, river_caustics(floor_at, v, lod), 0.5 * sunlit * exp(-lod * 0.35));
  // What's seen there was lit as in air, where wet stones glint; under
  // water none does, so nothing's brighter than pale stone would be.
  const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
  float pale = 0.45 * dot(sun / 3.14159265 + around, LUMA);
  vec3 dull = seen.rgb * min(1.0, pale / max(dot(seen.rgb, LUMA), 1e-4));
  vec3 bed = dull * gathered * exp(-RIVER_ABSORB * below / max(-sun_down.y, 0.4));
  vec3 through = bed * exp(-RIVER_ABSORB * path) + body * (1.0 - exp(-RIVER_ABSORB * 1.7 * path)) / (RIVER_ABSORB * 1.7) * 0.42;

  float nv = max(dot(n, -look), 0.0);
  float fresnel = 0.02 + 0.98 * pow(1.0 - nv, 5.0);
  Surface s;
  s.world = v_world;
  s.normal = n;
  s.uv = vec2(0.5);
  s.world_dx = dFdx(v_world);
  s.world_dy = dFdy(v_world);
  s.uv_dx = vec2(0.0);
  s.uv_dy = vec2(0.0);
  s.base = vec4(vec3(0.62, 0.65, 0.65) * (0.45 + 0.55 * grain) * cover, 1.0);
  s.emissive = vec4(through * (1.0 - fresnel) * (1.0 - cover), LOOK_SEA);
  s.params = vec4(0.0, mix(rough, 0.75, cover), 1.0, 0.0);
  s.look = vec4(0.0);
  s.pixel = gl_FragCoord.xy;
  vec4 lit = shade_surface(s);
  // Where it runs out to nothing over stones, it ends without a line.
  float edge = smoothstep(0.0, 0.02, simulated ? thick * max(-look.y, 0.05) : 1.0);
  frag = vec4(mix(seen.rgb, lit.rgb, edge), max(lit.a, 1.0));
}
