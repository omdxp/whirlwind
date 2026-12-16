// Surfaces beyond plain metallic-roughness, shared by the raster paths
// and the path tracer so both see the same: what each kind of surface is
// numbered, as `Look` in model.fn has them, and cloth's sheen.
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

bool look_is(float kind, float look) {
  return abs(kind - look) < 0.5;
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

#endif
