#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#endif
#ifdef MESH
#extension GL_EXT_mesh_shader : require
#endif
// variant: RAY_QUERY
// variant: LAYERED
// variant: LAYERED RAY_QUERY
// variant: MESH
// variant: MESH RAY_QUERY
// variant: MASKED
// variant: MASKED RAY_QUERY
// A mesh's fragment, shaded as `surface.glsl` describes from what its
// vertices pass on, with the fragment's own derivatives. Virtual meshes
// read their textures as layers, mesh shaders drawing only them. Built
// MASKED, a copy whose material alpha cuts leaves no surface where its
// base colour's alpha falls below the cutoff, and its back is lit as its
// front.
#ifdef MESH
#define LAYERED
#endif
layout(location = 0) in vec3 v_world;
layout(location = 1) in vec3 v_normal;
layout(location = 2) in vec2 v_uv;
#ifdef MESH
// Mesh shaders pass on only the triangle's instance, whose material is
// read here, keeping each vertex they place small.
layout(location = 3) perprimitiveEXT flat in uint v_instance;
#include "instances.glsl"
#else
// The instance's material, as `instances.glsl` lays it out.
layout(location = 3) flat in vec4 v_base;
layout(location = 4) flat in vec4 v_emissive;
layout(location = 5) flat in vec4 v_params;
layout(location = 6) flat in vec4 v_look;
#endif

#include "frame.glsl"
#include "sky.glsl"
#include "fog.glsl"
#include "gi.glsl"
#include "lights.glsl"
#define SURFACE_IMPLICIT_LOD
#include "surface.glsl"
#include "plant.glsl"

layout(location = 0) out vec4 frag;

void main() {
  Surface s;
  s.world = v_world;
  s.normal = v_normal;
  s.uv = v_uv;
  s.world_dx = dFdx(v_world);
  s.world_dy = dFdy(v_world);
  s.uv_dx = dFdx(v_uv);
  s.uv_dy = dFdy(v_uv);
#ifdef MESH
  s.base = instances[v_instance].base;
  s.emissive = instances[v_instance].emissive;
  s.params = instances[v_instance].params;
  s.look = instances[v_instance].look;
#else
  s.base = v_base;
  s.emissive = v_emissive;
  s.params = v_params;
  s.look = v_look;
#endif
  s.pixel = gl_FragCoord.xy;
#ifdef MASKED
  float there = solid_there(SURFACE_SAMPLE(base_tex, s).a, look_is(s.emissive.w, LOOK_LEAF), s.look, s.uv, vec2(s.uv_dx.x, s.uv_dy.x));
  if (dissolved(s.base.a, s.pixel) || there < surface_cutoff(s.params)) {
    discard;
  }
  s.base.a = 1.0;
  if (!gl_FrontFacing) {
    s.normal = -s.normal;
  }
  vec4 shaded = shade_surface(s);
#else
  vec4 shaded = shade_surface(s);
  // A light probe's capture marks what it sees from behind, as from
  // inside a wall, so a probe buried in one is told apart.
  if (frame.light_info.y != 0u && !gl_FrontFacing) {
    frag = vec4(0.0);
    return;
  }
#endif
  // Linear light: tone mapped once the frame is whole.
  frag = shaded;
}
