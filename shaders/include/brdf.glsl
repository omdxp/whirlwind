// The microfacet terms every surface's specular shares, drawn or path
// traced, so both reflect alike: GGX's distribution of normals, and
// Smith's shadowing and masking for it, height-correlated, as Heitz has it
// in "Understanding the Masking-Shadowing Function in Microfacet-Based
// BRDFs". Roughness is perceptual; the distribution's alpha is its square.
//
// Include after PI is defined.
#ifndef BRDF_GLSL
#define BRDF_GLSL

float ggx(float nh, float a) {
  float a2 = a * a;
  float d = nh * nh * (a2 - 1.0) + 1.0;
  return a2 / (PI * d * d);
}

// The share of microfacets both lit from `nl` and seen from `nv`.
float smith(float nv, float nl, float rough) {
  float a2 = rough * rough * rough * rough;
  float seen = nl * sqrt(nv * nv * (1.0 - a2) + a2);
  float lit = nv * sqrt(nl * nl * (1.0 - a2) + a2);
  return 2.0 * nv * nl / max(seen + lit, 1e-8);
}

#endif
