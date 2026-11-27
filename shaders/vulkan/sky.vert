#version 450
// A triangle covering the frame at the far plane, where the sky is drawn
// behind everything else.
layout(location = 0) out vec2 v_ndc;

void main() {
  vec2 corner = vec2(float((gl_VertexIndex << 1) & 2), float(gl_VertexIndex & 2));
  v_ndc = corner * 2.0 - 1.0;
  gl_Position = vec4(v_ndc, 1.0, 1.0);
}
