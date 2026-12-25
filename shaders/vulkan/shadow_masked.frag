#version 450
// What a copy whose material alpha cuts casts into a shadow map: nothing
// where its base colour's alpha falls below its cutoff.
layout(location = 0) in vec2 v_uv;
// Its cutoff, and its base colour's alpha.
layout(location = 1) flat in vec2 v_cut;

layout(set = 1, binding = 0) uniform sampler2D base_tex;

void main() {
  if (texture(base_tex, v_uv).a * v_cut.y < v_cut.x) {
    discard;
  }
}
