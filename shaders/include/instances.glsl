// What each drawn copy of a mesh has of its own: where it is, and its
// material's base color, emission with what the surface is, metallic,
// roughness, normal scale and whether it has a normal texture, and the
// parameters of its kind, which for a copy of a virtual mesh, always
// plain, are its textures' layer, or -1. Each copy is here once a frame,
// however many passes draw it: a pass lists those it draws in `listed`, and
// a draw reads which from `gl_InstanceIndex`, its first's place added in.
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

#ifdef LISTED
layout(std430, set = 0, binding = 17) readonly buffer Listed {
  uint listed[];
};
#endif
