#version 450
// A triangle covering the frame, for shading what the visibility buffer
// holds at each pixel; the depth written is the buffer's.
void main() {
  vec2 corner = vec2(float((gl_VertexIndex << 1) & 2), float(gl_VertexIndex & 2));
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}
