#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#endif
// variant: RAY_QUERY
// The world seen from under a river, or from a lens half in it, where only
// what of the frame is under the surface as it moves: what's near coloured by the water
// between, what's far lost in it; the bed lit in moving lines; the sun
// coming down in shafts where the waves gather it; and specks and bubbles
// drifting by with the flow.
#include "frame.glsl"
#include "sky.glsl"
#define SUN_SHADOW_SURFACES
#include "sun_shadow.glsl"
#define RIVER_SET 1
#include "river.glsl"
#include "river_look.glsl"

layout(location = 0) out vec4 frag;

// How far before the eye the lens meets the water, and how wide the line it
// meets it in is, metres.
const float LENS_OUT = 0.12;
const float LINE_WIDE = 0.002;

// Specks in the water along `d` from the eye, `v` carrying them: each in a
// cell of its own, over a few shells round the eye.
vec2 specks(vec3 d, vec2 v) {
  vec2 sum = vec2(0.0);
  vec3 last = vec3(1e9);
  for (int k = 1; k <= 7; k++) {
    float r = 0.28 * float(k) * (1.0 + 0.12 * float(k));
    float cell = 0.16;
    vec3 p = frame.eye.xyz + d * r - vec3(v.x, -0.02, v.y) * river.time.x;
    vec3 c = floor(p / cell);
    // A cell two shells pass through is seen once.
    if (c == last) {
      continue;
    }
    last = c;
    // Nothing's cut off where a cell ends.
    vec3 in_cell = min(p / cell - c, 1.0 - (p / cell - c));
    float whole = smoothstep(0.0, 0.18, min(in_cell.x, min(in_cell.y, in_cell.z)));
    uvec3 key = uvec3(ivec3(c) + 100000);
    vec3 at = (c + 0.15 + 0.7 * vec3(river_hash(key), river_hash(key + 5u), river_hash(key + 11u))) * cell;
    vec3 to = at + vec3(v.x, -0.02, v.y) * river.time.x - frame.eye.xyz;
    float along = dot(to, d);
    float off = length(to - d * along);
    float wide = mix(0.0006, 0.0022, river_hash(key + 23u));
    float soft = max(wide, along * 0.0011);
    float keep = step(0.45, river_hash(key + 41u));
    sum.x += whole * keep * smoothstep(soft, soft * 0.3, off) * (wide / soft) * step(0.12, along);
    // Now and then a bubble, a bright ring.
    // Few, small, wobbling as they go, no more than a thin bright rim and
    // a point of light, and out of focus right by the lens.
    float bubble = step(0.985, river_hash(key + 53u));
    float big = 0.0009 + 0.0022 * pow(river_hash(key + 61u), 3.0);
    vec2 round_it = vec2(dot(to, normalize(cross(d, vec3(0.0, 1.0, 0.0)))), to.y - d.y * along) / big;
    float wobble = 0.18 * sin(river.time.x * (7.0 + 5.0 * river_hash(key + 71u)));
    round_it *= vec2(1.0 - wobble, 1.0 + wobble);
    float at_rim = length(round_it);
    float blur = 0.12 + 0.5 * smoothstep(0.9, 0.3, along);
    float rim = smoothstep(1.0 + blur, 1.0, at_rim) * smoothstep(0.86 - blur, 1.0, at_rim) * (0.35 + 0.65 * smoothstep(-0.6, 0.9, round_it.y / max(at_rim, 0.1)));
    float glint = smoothstep(0.3 + blur, 0.05, length(round_it - vec2(-0.32, 0.45)));
    sum.y += whole * bubble * (0.5 * rim + glint) * smoothstep(0.25, 0.5, along);
  }
  return sum;
}

// A smooth value from 0 to 1 at `p`, changing over time with `p.z`.
float swirl(vec3 p) {
  vec3 c = floor(p);
  vec3 f = p - c;
  f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  uvec3 k = uvec3(ivec3(c) + 4096);
  float near = mix(mix(river_hash(k), river_hash(k + uvec3(1, 0, 0)), f.x),
    mix(river_hash(k + uvec3(0, 1, 0)), river_hash(k + uvec3(1, 1, 0)), f.x), f.y);
  k.z += 1u;
  float far = mix(mix(river_hash(k), river_hash(k + uvec3(1, 0, 0)), f.x),
    mix(river_hash(k + uvec3(0, 1, 0)), river_hash(k + uvec3(1, 1, 0)), f.x), f.y);
  return mix(near, far, f.z);
}

// How far, as a share of the picture's height, the water between bends
// what's `dist` metres off at `at`: slow swells of warmer and colder water
// across the whole view and finer shivers over them, hardly any up close.
vec2 bent(vec2 at, float dist) {
  float t = river.time.x;
  vec2 slow = vec2(swirl(vec3(at * 3.1 + vec2(t * 0.11, 0.0), t * 0.62)), swirl(vec3(at * 3.1 + vec2(31.0, t * 0.09), t * 0.55))) - 0.5;
  vec2 fine = vec2(swirl(vec3(at * vec2(9.0, 15.0) + vec2(0.0, t * 0.5), t * 1.5)), swirl(vec3(at * vec2(8.0, 17.0) + vec2(57.0, t * 0.42), t * 1.3))) - 0.5;
  return (slow * 0.021 + fine * 0.0105) * (1.0 - exp(-0.38 * dist));
}

// Steps of the shafts' march to a look at the sun, and how wide, as the
// sine of its angular radius, what's under water sees it.
const int SUN_EVERY = 4;
const float SUN_WIDE = 0.12;

// How much of the sun is seen from `p` on the water, the `k`th look of a
// pixel's, all of them spread evenly over its disc from `start` round it.
float sun_over(vec3 p, int k, float start) {
  vec3 sun = -normalize(frame.light_dir.xyz);
#ifdef RAY_QUERY
  float r = SUN_WIDE * sqrt((float(k) + 0.5) / 7.0);
  float a = 2.3999632 * float(k) + 6.2831853 * start;
  vec3 side = normalize(abs(sun.y) < 0.99 ? cross(sun, vec3(0.0, 1.0, 0.0)) : cross(sun, vec3(1.0, 0.0, 0.0)));
  vec3 way = normalize(sun + side * (r * cos(a)) + cross(side, sun) * (r * sin(a)));
  way.y = max(way.y, 0.001);
  return sky_visible(p, normalize(way), 0.0) * cloud_shadow(p);
#else
  return sunlight(p, vec3(0.0, 1.0, 0.0), 1.0, 1.0);
#endif
}

void main() {
  vec2 size = vec2(textureSize(river_behind, 0));
  vec2 uv = gl_FragCoord.xy / size;
  vec4 seen = texelFetch(river_behind, ivec2(gl_FragCoord.xy), 0);
  vec4 dry = vec4(seen.rgb, 1.0);
  // How far this much of the lens is over the water that's there.
  vec3 lens = frame.eye.xyz + LENS_OUT * normalize(river_point(uv, 1.0) - frame.eye.xyz);
  float over = lens.y - river.region.w - textureLod(river_water, river_uv(lens.xz), 0.0).x;
  if (over > LINE_WIDE) {
    frag = dry;
    return;
  }
  // What's far shimmers through the moving water; what's near in front of
  // it doesn't smear into it.
  vec2 at = vec2(uv.x * size.x / size.y, uv.y);
  float away = min(length(river_point(uv, seen.a) - frame.eye.xyz), 60.0);
  vec2 through = clamp(uv + bent(at, away) * vec2(size.y / size.x, 1.0), 0.5 / size, 1.0 - 0.5 / size);
  vec4 moved = textureLod(river_behind, through, 0.0);
  float there = min(length(river_point(through, moved.a) - frame.eye.xyz), 60.0);
  // An edge between near and far takes the lesser bend of the two.
  through = clamp(uv + bent(at, min(away, there)) * vec2(size.y / size.x, 1.0), 0.5 / size, 1.0 - 0.5 / size);
  seen = vec4(textureLod(river_behind, through, 0.0).rgb, texelFetch(river_behind, ivec2(through * size), 0).a);
  uv = through;
  vec3 p = river_point(uv, seen.a);
  vec3 d = normalize(p - frame.eye.xyz);
  float dist = min(length(p - frame.eye.xyz), 60.0);
  vec2 flow = textureLod(river_flow, river_uv(frame.eye.xz), 0.0).zw;
  vec3 down = river_sun_down();
  vec3 sun = frame.light_color.rgb;
  vec3 around = sky_irradiance(vec3(0.0, 1.0, 0.0));
  vec3 c = seen.rgb;
  if (p.y < river.region.w - 0.03 && dist < 40.0) {
    float below = river.region.w - p.y;
    c *= mix(1.0, river_caustics(p, flow, 0.0), 0.55) * exp(-RIVER_ABSORB * below);
  }
  // What's lost along the way: the water's own colour, and a little of
  // every colour to what drifts in it.
  vec3 dim = RIVER_ABSORB * 0.8 + 0.06;
  // Light scattered in along the way, brightest looking up at the sun.
  float cosine = dot(d, -down);
  float forward = 0.35 + 2.6 * pow(max(cosine, 0.0), 6.0) + 0.5 * max(cosine, 0.0);
  const int STEPS = 28;
  float reach = min(dist, 14.0);
  float start = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * mod(frame.trace.y, 64.0), vec2(0.06711056, 0.00583715))));
  vec3 gathered = vec3(0.0);
  // Whether the sun gets to the water, asked anew every few steps, about
  // where that step's light came in: a bridge's shade lies in the shafts
  // as a dark gap. The surface scatters it, so it's as if from a wide sun,
  // and comes and goes softly.
  float open = 0.0;
  float all_open = 0.0;
  float asked = 0.0;
  for (int i = 0; i < STEPS; i++) {
    float t = reach * (float(i) + start) / float(STEPS);
    vec3 q = frame.eye.xyz + d * t;
    float below = max(river.region.w - q.y, 0.0);
    if (q.y > river.region.w + 0.5) {
      break;
    }
    // Shafts: the same gathering the bed shows, broader, all the way down
    // the light's own path.
    vec2 top = q.xz - down.xz * below / max(-down.y, 0.3);
    if (i % SUN_EVERY == 0) {
      open = sun_over(vec3(top.x, river.region.w + 0.05, top.y), i / SUN_EVERY, start);
      all_open += open;
      asked += 1.0;
    }
    float bend = river_ripples(top, flow, 1.7, 3.0).w;
    float shaft = clamp(1.0 - bend * 3.4, 0.05, 5.0);
    shaft *= shaft;
    vec3 lit = sun * open * shaft * forward * exp(-dim * below / max(-down.y, 0.4)) * 0.6 + around * exp(-dim * below * 0.6);
    gathered += lit * exp(-dim * t) * reach / float(STEPS);
  }
  vec3 murk = gathered * vec3(0.0064, 0.0102, 0.0090);
  c = c * exp(-dim * dist) + murk;
  open = all_open / max(asked, 1.0);
  vec2 s = specks(d, flow);
  c += (sun * open * 0.14 * forward + around * 0.35) * (s.x * 0.5 + s.y * 0.8);
  // The water climbs the lens a little where it meets it, a dark line.
  float in_it = smoothstep(LINE_WIDE, 0.0, over);
  c *= mix(0.45, 1.0, smoothstep(0.0, LINE_WIDE * 1.5, abs(over)));
  frag = vec4(mix(dry.rgb, c, in_it), 1.0);
}
