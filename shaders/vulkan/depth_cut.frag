#version 450
#extension GL_GOOGLE_include_directive : require
// A copy whose material alpha cuts, drawn for its depth alone before it's
// shaded: nothing where its base colour's alpha falls below its cutoff,
// judged just as `mesh.frag` built MASKED judges it, so what's shaded
// after is what's here.
layout(location = 2) in vec2 v_uv;
layout(location = 3) flat in vec4 v_base;
layout(location = 4) flat in vec4 v_emissive;
layout(location = 5) flat in vec4 v_params;
layout(location = 6) flat in vec4 v_look;

layout(set = 1, binding = 0) uniform sampler2D base_tex;

#include "frame.glsl"
#include "plant.glsl"
#include "weather.glsl"
#include "season.glsl"

void main() {
  float there = solid_there(texture(base_tex, v_uv).a, abs(v_emissive.w - 10.0) < 0.5, v_look, v_uv, vec2(dFdx(v_uv.x), dFdy(v_uv.x)));
  if (dissolved(v_base.a, gl_FragCoord.xy) || there < mod(floor(v_params.w * 0.5), 256.0) / 255.0) {
    discard;
  }
}
