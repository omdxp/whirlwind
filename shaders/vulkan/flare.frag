#version 450
// The flare the sun leaves in the lens, by how much of it is in sight:
// points of light round it, a faint streak across the frame and faint discs
// opposite it. What stands before it, a cloud, a roof or a tree, dims it
// or puts it out.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(set = 0, binding = 1) uniform sampler2D depth;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // Where the sun is on screen, in texture coordinates; the frame's width
  // over its height; and how strong the flare is.
  vec4 sun;
  // Its colour, and how bright the sky before it is with nothing there.
  vec4 light;
} pc;

const float GOLDEN = 2.39996323;
const int LOOKS = 20;
// How far round the sun's middle is looked at for what covers it.
const float DISC = 0.012;

// The share of the sun in sight, clouds before it counted by how bright
// they leave it.
float in_sight() {
  float seen = 0.0;
  for (int i = 0; i < LOOKS; i++) {
    float r = DISC * sqrt((float(i) + 0.5) / float(LOOKS));
    float a = float(i) * GOLDEN;
    vec2 at = pc.sun.xy + vec2(cos(a) / pc.sun.z, sin(a)) * r;
    if (textureLod(depth, at, 0.0).r > 0.9999999) {
      float bright = dot(textureLod(scene, at, 0.0).rgb, vec3(0.2126, 0.7152, 0.0722));
      seen += clamp(bright / pc.light.w, 0.0, 1.0);
    }
  }
  return seen / float(LOOKS);
}

// A disc of light `size` across round `at`, brighter at its rim.
float ghost(vec2 p, vec2 at, float size) {
  float d = length(p - at) / size;
  return smoothstep(1.0, 0.93, d) * (0.35 + 0.65 * d * d);
}

void main() {
  float seen = in_sight() * pc.sun.w;
  if (seen <= 0.0) {
    frag = vec4(0.0, 0.0, 0.0, 1.0);
    return;
  }
  vec2 d = (v_uv - pc.sun.xy) * vec2(pc.sun.z, 1.0);
  float r = length(d);
  float a = atan(d.y, d.x);
  // Points as an aperture of eight blades gives, no two as long.
  float points = pow(abs(cos(a * 4.0 + 0.35)), 48.0) * (0.75 + 0.25 * cos(a * 3.0 + 1.0));
  vec3 flare = vec3(1.0, 0.86, 0.66)
    * (0.9 * exp(-r * 22.0) + 0.30 * points * exp(-r * 9.0) + 0.10 * exp(-r * 4.0));
  flare += vec3(1.0, 0.62, 0.34) * 0.07 * exp(-abs(d.y) * 130.0) * exp(-abs(d.x) * 3.0);
  flare += vec3(1.0, 0.72, 0.45) * 0.05 * exp(-abs(d.y) * 40.0) * exp(-abs(d.x) * 3.4);
  // The discs lie along the line through the middle of the frame.
  vec2 p = (v_uv - 0.5) * vec2(pc.sun.z, 1.0);
  vec2 s = (pc.sun.xy - 0.5) * vec2(pc.sun.z, 1.0);
  flare += vec3(0.55, 0.85, 0.50) * 0.007 * ghost(p, s * 0.45, 0.035);
  flare += vec3(1.0, 0.60, 0.30) * 0.005 * ghost(p, s * -0.35, 0.07);
  flare += vec3(0.45, 0.65, 1.0) * 0.005 * ghost(p, s * -0.80, 0.045);
  flare += vec3(0.80, 0.50, 0.90) * 0.003 * ghost(p, s * -1.45, 0.14);
  frag = vec4(flare * pc.light.rgb * seen, 1.0);
}
