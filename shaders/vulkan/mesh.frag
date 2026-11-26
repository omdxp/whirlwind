#version 450
// Diffuse and specular light from one directional light, plus a sky and
// ground ambient term, on the draw's color. Colors are given in sRGB and
// lit in linear space.
layout(location = 0) in vec3 v_world;
layout(location = 1) in vec3 v_normal;
layout(location = 2) in vec2 v_uv;

layout(set = 0, binding = 0) uniform Frame {
  mat4 view_proj;
  vec4 eye;
  vec4 light_dir;
  vec4 light_color;
  vec4 ambient;
} frame;

layout(push_constant) uniform Push {
  mat4 model;
  vec4 color;
} pc;

layout(location = 0) out vec4 frag;

void main() {
  vec3 base = pow(pc.color.rgb, vec3(2.2));
  vec3 n = normalize(v_normal);
  vec3 l = normalize(-frame.light_dir.xyz);
  vec3 v = normalize(frame.eye.xyz - v_world);
  vec3 h = normalize(l + v);
  float diffuse = max(dot(n, l), 0.0);
  float specular = pow(max(dot(n, h), 0.0), 48.0) * step(0.0, diffuse);
  vec3 sky = mix(frame.ambient.rgb * 0.5, frame.ambient.rgb, n.y * 0.5 + 0.5);
  vec3 lit = base * (sky + frame.light_color.rgb * diffuse) + frame.light_color.rgb * specular * 0.25;
  frag = vec4(pow(lit, vec3(1.0 / 2.2)), pc.color.a);
}
