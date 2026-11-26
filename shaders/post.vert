#version 450
// A triangle covering the whole frame, with texture coordinates that run
// 0 to 1 across what's visible, top row at 0.
layout(location = 0) out vec2 v_uv;
void main() {
  vec2 corner = vec2(float((gl_VertexIndex << 1) & 2), float(gl_VertexIndex & 2));
  v_uv = vec2(corner.x, 1.0 - corner.y);
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}
