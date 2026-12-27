#version 450
#extension GL_GOOGLE_include_directive : require
// A copy whose material alpha cuts, drawn for its depth alone before it's
// shaded: nothing where its base colour's alpha falls below its cutoff,
// judged just as `mesh.frag` built MASKED judges it, so what's shaded
// after is what's here.
layout(location = 2) in vec2 v_uv;
layout(location = 3) flat in vec4 v_base;
layout(location = 5) flat in vec4 v_params;

layout(set = 1, binding = 0) uniform sampler2D base_tex;

#include "frame.glsl"
#include "plant.glsl"

void main() {
  if (dissolved(v_base.a, gl_FragCoord.xy) || texture(base_tex, v_uv).a < mod(floor(v_params.w * 0.5), 256.0) / 255.0) {
    discard;
  }
}
