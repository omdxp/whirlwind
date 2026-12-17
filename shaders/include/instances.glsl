// What each drawn copy of a mesh has of its own: where it is, and its
// material's base color, emission with what the surface is, metallic,
// roughness, normal scale and whether it has a normal texture, and the
// parameters of its kind. A draw reads its copies from
// `gl_InstanceIndex`, its first copy's index added in.
struct Instance {
  mat4 model;
  vec4 base;
  vec4 emissive;
  vec4 params;
  vec4 look;
};

layout(std430, set = 0, binding = 2) readonly buffer Instances {
  Instance instances[];
};
