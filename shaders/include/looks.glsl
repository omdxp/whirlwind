// Surfaces beyond plain metallic-roughness, shared by the raster paths
// and the path tracer so both see the same: what each kind of surface is
// numbered, as `Look` in model.fn has them; cloth's sheen; hair's fibres;
// an eye's sclera, iris and cornea; and skin's light, bled through its
// surface where it's drawn, which the path tracer follows inside it.
//
// Include after PI is defined.
#ifndef LOOKS_GLSL
#define LOOKS_GLSL

const float LOOK_PLAIN = 0.0;
const float LOOK_SEA = 1.0;
const float LOOK_WATER = 2.0;
const float LOOK_CLOTH = 3.0;
const float LOOK_SKIN = 4.0;
const float LOOK_HAIR = 5.0;
const float LOOK_EYE = 6.0;
const float LOOK_WINDOW = 7.0;
const float LOOK_GROUND = 8.0;
const float LOOK_CRAG = 9.0;
const float LOOK_LEAF = 10.0;
const float LOOK_WORN = 11.0;

bool look_is(float kind, float look) {
  return abs(kind - look) < 0.5;
}

// How much of a film rain leaves on a surface of `kind`, a `LOOK_`: all
// over what's hard and shut, little on grass, soil, leaves and cloth, where
// it runs in or beads and doesn't shine.
float rain_film(float kind) {
  return look_is(kind, LOOK_GROUND) || look_is(kind, LOOK_CRAG) || look_is(kind, LOOK_LEAF) || look_is(kind, LOOK_CLOTH) ? 0.3 : 1.0;
}

// What a leaf lets through of the light on its far side, over what it
// sends back of the light on its near one: yellower, since the blue and
// some of the red are taken on the way.
const vec3 LEAF_THROUGH = vec3(1.2, 1.05, 0.45);

// The light through a leaf of colour `base` from `l` behind it toward `v`
// before it, `face` its own flat side turned toward `v`: spread evenly,
// and gathered a little about the way it was going, so leaves before the
// sun are rimmed with light. Its cosine is applied.
vec3 leaf_through(vec3 base, vec3 face, vec3 v, vec3 l) {
  float onto = max(-dot(face, l), 0.0);
  float ahead = max(-dot(v, l), 0.0);
  float gathered = 0.75 + 1.75 * ahead * ahead * ahead * ahead * ahead * ahead;
  return base * LEAF_THROUGH * onto * gathered / PI;
}

// How much light cloth's sheen sends back all told, lit evenly from
// every side: rows by roughness and columns by the cosine of the angle to
// the normal, both 0 to 1 in sevenths, integrated from `sheen_lobe`.
const float SHEEN_ALBEDO[64] = float[](
  5.4900, 0.3160, 0.0135, 0.0002, 0.0000, 0.0000, 0.0000, 0.0000,
  2.7710, 0.6459, 0.1698, 0.0370, 0.0058, 0.0005, 0.0000, 0.0000,
  1.4607, 0.6673, 0.3531, 0.1816, 0.0859, 0.0347, 0.0102, 0.0009,
  1.0425, 0.5975, 0.3919, 0.2571, 0.1626, 0.0954, 0.0481, 0.0160,
  0.8478, 0.5425, 0.3939, 0.2892, 0.2087, 0.1444, 0.0920, 0.0490,
  0.7405, 0.5045, 0.3880, 0.3034, 0.2357, 0.1786, 0.1291, 0.0851,
  0.6752, 0.4783, 0.3814, 0.3102, 0.2522, 0.2022, 0.1575, 0.1164,
  0.6327, 0.4599, 0.3756, 0.3137, 0.2630, 0.2188, 0.1788, 0.1414
);

// The sheen's albedo seen at cosine `nv` with roughness `rough`, at most
// 1: the visibility term runs away at grazing angles.
float sheen_albedo(float nv, float rough) {
  vec2 at = clamp(vec2(nv, rough), 0.0, 1.0) * 7.0;
  ivec2 lo = min(ivec2(at), ivec2(6));
  vec2 t = at - vec2(lo);
  float a = mix(SHEEN_ALBEDO[lo.y * 8 + lo.x], SHEEN_ALBEDO[lo.y * 8 + lo.x + 1], t.x);
  float b = mix(SHEEN_ALBEDO[(lo.y + 1) * 8 + lo.x], SHEEN_ALBEDO[(lo.y + 1) * 8 + lo.x + 1], t.x);
  return min(mix(a, b, t.y), 1.0);
}

// Cloth's sheen from `l` toward `v` about `n`, its cosine not applied:
// the Charlie distribution of Estevez and Kulla, "Production Friendly
// Microfacet Sheen BRDF", with Neubelt and Pettineo's visibility.
vec3 sheen_lobe(vec4 sheen, vec3 n, vec3 v, vec3 l) {
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  float nh = clamp(dot(n, normalize(l + v)), 0.0, 1.0);
  float inv = 1.0 / max(sheen.a * sheen.a, 0.0049);
  float d = (2.0 + inv) * pow(max(1.0 - nh * nh, 0.0), 0.5 * inv) / (2.0 * PI);
  float vis = 1.0 / (4.0 * (nl + nv - nl * nv) + 1e-4);
  return sheen.rgb * d * vis;
}

// What's left for the layer under the sheen, seen at cosine `nv` and lit
// at `nl`: the light the sheen sends back taken off, as
// KHR_materials_sheen has it.
float sheen_scaling(vec4 sheen, float nv, float nl) {
  float top = max(sheen.r, max(sheen.g, sheen.b));
  return min(1.0 - top * sheen_albedo(nv, sheen.a), 1.0 - top * sheen_albedo(nl, sheen.a));
}

// A hair fibre's light from `l` toward `v`, its cosine applied: three
// lobes about the strand's tangent `t`, as Marschner et al.'s "Light
// Scattering from Human Hair Fibers" has them, in the shape d'Eon et al.
// and Karis use: a white reflection off the cuticle tilted toward the
// root by `shift` radians, light through the fibre coloured by it once,
// and light reflected inside it coloured twice, each spread along the
// strand by `rough` radians; and the light scattered between many fibres,
// diffusely, in the hair's colour.
vec3 hair_light(vec3 color, float shift, float rough, vec3 t, vec3 v, vec3 l) {
  float sin_i = clamp(dot(l, t), -1.0, 1.0);
  float sin_r = clamp(dot(v, t), -1.0, 1.0);
  float cos_i = sqrt(1.0 - sin_i * sin_i);
  vec3 lp = l - t * sin_i;
  vec3 vp = v - t * sin_r;
  float cos_phi = dot(lp, vp) * inversesqrt(max(dot(lp, lp) * dot(vp, vp), 1e-8));
  float cos_half = sqrt(clamp(0.5 + 0.5 * cos_phi, 0.0, 1.0));
  float b = max(rough, 0.04);
  float s = sin_i + sin_r;
  float r = exp(-0.5 * pow((s - 2.0 * shift) / b, 2.0)) / (b * 2.5066);
  float tt = exp(-0.5 * pow((s + shift) / (0.5 * b), 2.0)) / (0.5 * b * 2.5066);
  float trt = exp(-0.5 * pow((s + 3.0 * shift) / (2.0 * b), 2.0)) / (2.0 * b * 2.5066);
  float fresnel = 0.0465 + 0.9535 * pow(1.0 - sqrt(clamp(0.5 + 0.5 * dot(l, v), 0.0, 1.0)), 5.0);
  vec3 lobes = vec3(r * 0.25 * cos_half * fresnel);
  lobes += tt * (1.0 - fresnel) * (1.0 - fresnel) * color * exp(-3.65 * cos_phi - 3.98);
  lobes += trt * (1.0 - fresnel) * (1.0 - fresnel) * fresnel * color * color * exp(17.0 * cos_phi - 16.78);
  vec3 scattered = color * (0.6 / PI);
  return (lobes + scattered) * cos_i;
}

// Hair lit evenly from every side, as `hair_light` integrates to: what
// the sky and the probes give it.
vec3 hair_around(vec3 color) {
  return color * 0.6 + vec3(0.02);
}

// An eye at `uv`, its texture coordinates across the front of the eyeball
// from 0 to 1 with the middle of the iris at the centre, seen along `v`
// from the frame `t`, `b`, `n` they run in: `look` holds the iris's and
// pupil's radii, as shares of the half width, and how deep the iris lies
// under the cornea, likewise. Gives the colour under the cornea, the
// iris's own `iris` colour seen through it where it's looked through,
// and how rough the surface is, the cornea smooth and the sclera a little
// less so.
void eye_surface(vec2 uv, vec3 t, vec3 b, vec3 n, vec3 v, vec3 iris, vec4 look, out vec3 color, out float rough) {
  vec2 at = uv * 2.0 - 1.0;
  float r = length(at);
  rough = 0.12;
  // The sclera: white, reddening toward the back.
  color = mix(vec3(0.82, 0.78, 0.74), vec3(0.75, 0.55, 0.5), smoothstep(0.75, 1.0, r));
  if (r < look.x * 1.12) {
    rough = 0.02;
    // The iris through the cornea, displaced by the cornea's refraction,
    // index 1.376, toward where the view ray meets it below.
    vec3 bent = refract(-v, n, 1.0 / 1.376);
    vec2 slide = vec2(dot(bent, t), dot(bent, b)) / max(-dot(bent, n), 0.2);
    vec2 seen = at + slide * look.z;
    float ir = length(seen);
    float around = atan(seen.y, seen.x);
    // Fibres running out from the pupil, a darker ring at the rim, and
    // the limbus where it meets the sclera.
    float fibres = 0.75 + 0.25 * sin(around * 37.0 + sin(around * 11.0) * 2.0) * sin(ir * 40.0);
    vec3 col = iris * fibres * mix(1.0, 0.45, smoothstep(0.7 * look.x, look.x, ir));
    col = ir < look.y ? vec3(0.01) : col;
    float limbus = smoothstep(look.x * 0.95, look.x * 1.12, r);
    color = mix(col, color * 0.8, limbus);
  }
}

// Light that enters skin and leaves it nearby, as the raster paths draw
// it: each colour bled across the surface as far as `scatter` metres
// says, red farthest, by bending its normal back toward the smooth one
// and letting its light wrap past where the surface turns away. Gives the
// cosine-weighted shares of light from `l` reaching the eye for red,
// green and blue.
vec3 skin_wrap(vec3 n, vec3 smooth_n, vec3 l, vec3 scatter) {
  vec3 w = clamp(scatter / 0.004, 0.0, 1.0);
  vec3 lit;
  for (int c = 0; c < 3; c++) {
    vec3 nc = normalize(mix(n, smooth_n, w[c]));
    float wrap = 0.5 * w[c];
    lit[c] = max((dot(nc, l) + wrap) / ((1.0 + wrap) * (1.0 + wrap)), 0.0);
  }
  return lit;
}

#endif
