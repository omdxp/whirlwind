#version 450
#extension GL_GOOGLE_include_directive : require
// A mesh vertex placed in the world by its instance's model matrix and
// seen through the frame's camera.
layout(location = 0) in vec3 pos;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec2 uv;

#include "frame.glsl"

#define LISTED
#include "instances.glsl"

const float PI = 3.14159265359;
#include "looks.glsl"
#include "plant.glsl"

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec3 v_normal;
layout(location = 2) out vec2 v_uv;
layout(location = 3) flat out vec4 v_base;
layout(location = 4) flat out vec4 v_emissive;
layout(location = 5) flat out vec4 v_params;
layout(location = 6) flat out vec4 v_look;
// Placed exactly as `motion.vert` places a moving copy again, depth for
// depth.
invariant gl_Position;

void main() {
  Instance inst = instances[listed[gl_InstanceIndex]];
  vec4 world = inst.model * vec4(pos, 1.0);
  // A plant's look says how far it gives to the wind; nothing else drawn
  // here, plain or a leaf, has one.
  bool leaf = look_is(inst.emissive.w, LOOK_LEAF);
  if (inst.look.w > 0.0 && (leaf || look_is(inst.emissive.w, LOOK_PLAIN))) {
    vec3 foot = inst.model[3].xyz;
    world.xyz += wind_moves(world.xyz, foot, world.y - foot.y, inst.look.w, leaf);
  }
  v_world = world.xyz;
  v_normal = mat3(inst.model) * normal;
  v_base = inst.base;
  v_emissive = inst.emissive;
  v_params = inst.params;
  v_look = inst.look;
  v_uv = uv;
  gl_Position = frame.view_proj * world;
}
