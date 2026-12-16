// The atmosphere's tables, as the passes that build the sky read them:
// what gets through, and, unless the shader defines SKY_WRITES_MULTI to
// write it, the light scattered more than once. Each is read blended
// between its four nearest texels.
//
// Include after atmosphere.glsl.

layout(std430, set = 0, binding = 0) readonly buffer TransmittanceTable {
  vec4 transmittance_table[];
};

#ifndef SKY_WRITES_MULTI
layout(std430, set = 0, binding = 1) readonly buffer MultiTable {
  vec4 multi_table[];
};
#endif

// The four texels round `uv` in a `w` by `h` table, clamped to its edge,
// and how far between them it falls.
void table_corners(vec2 uv, uint w, uint h, out uint i00, out uint i10, out uint i01, out uint i11, out vec2 f) {
  vec2 p = clamp(uv * vec2(w, h) - 0.5, vec2(0.0), vec2(w - 1u, h - 1u));
  uvec2 a = uvec2(floor(p));
  uvec2 b = min(a + 1u, uvec2(w - 1u, h - 1u));
  f = p - vec2(a);
  i00 = a.y * w + a.x;
  i10 = a.y * w + b.x;
  i01 = b.y * w + a.x;
  i11 = b.y * w + b.x;
}

// What gets through from `r` from the planet's middle toward `mu` from
// straight up, to the top of the air.
vec3 transmittance_at(float r, float mu) {
  uint i00;
  uint i10;
  uint i01;
  uint i11;
  vec2 f;
  table_corners(transmittance_uv(r, mu), TRANSMITTANCE_W, TRANSMITTANCE_H, i00, i10, i01, i11, f);
  vec3 top = mix(transmittance_table[i00].rgb, transmittance_table[i10].rgb, f.x);
  vec3 bottom = mix(transmittance_table[i01].rgb, transmittance_table[i11].rgb, f.x);
  return mix(top, bottom, f.y);
}

#ifndef SKY_WRITES_MULTI
// The light scattered more than once reaching `r` from the planet's middle
// with the sun `mu_sun` from straight up, per unit of scattering.
vec3 multi_at(float r, float mu_sun) {
  vec2 uv = vec2(mu_sun * 0.5 + 0.5, clamp((r - GROUND_KM) / (TOP_KM - GROUND_KM), 0.0, 1.0));
  uint i00;
  uint i10;
  uint i01;
  uint i11;
  vec2 f;
  table_corners(uv, MULTI_W, MULTI_H, i00, i10, i01, i11, f);
  vec3 top = mix(multi_table[i00].rgb, multi_table[i10].rgb, f.x);
  vec3 bottom = mix(multi_table[i01].rgb, multi_table[i11].rgb, f.x);
  return mix(top, bottom, f.y);
}
#endif
