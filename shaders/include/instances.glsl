// What each drawn copy of a mesh has of its own: where it is, and its
// material's base color, emission, and metallic, roughness, normal scale
// and whether it has a normal texture. A draw reads its copies from
// `gl_InstanceIndex`, its first copy's index added in.
struct Instance {
  mat4 model;
  vec4 base;
  vec4 emissive;
  vec4 params;
};

layout(std430, set = 0, binding = 2) readonly buffer Instances {
  Instance instances[];
};
