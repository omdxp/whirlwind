#version 450
// What an upscaler builds the picture up from, at the size the world was
// drawn: its colour with lone specks evened out, how far each pixel was
// on screen last frame, and where what's seen changes in ways that
// doesn't say.
layout(location = 0) in vec2 v_uv;

layout(set = 0, binding = 0) uniform sampler2D current;
layout(set = 0, binding = 1) uniform sampler2D depth;
// How far what moved on its own was last frame, from here, marked by its
// alpha; elsewhere the camera's movement alone says.
layout(set = 0, binding = 2) uniform sampler2D motion;

layout(push_constant) uniform Push {
  // From this frame's clip space, nudged, to last frame's, which isn't.
  mat4 reproject;
  // x and y how far the camera was nudged this frame, in clip space.
  vec4 params;
} pc;

layout(location = 0) out vec4 o_color;
layout(location = 1) out vec2 o_moved;
layout(location = 2) out float o_changing;

// How many times brighter than those round it a lamp a pixel wide is.
const float LAMP = 4.0;

float luma(vec3 c) {
  return dot(c, vec3(0.25, 0.5, 0.25));
}

void main() {
  ivec2 size = textureSize(current, 0);
  ivec2 p = ivec2(gl_FragCoord.xy);
  vec3 now = max(texelFetch(current, p, 0).rgb, vec3(0.0));
  // A pixel lit by one ray that happened to meet something, or to miss it,
  // stands out from all those round it: it's brought to where they end, so
  // it isn't taken for detail. One far brighter than they are is a lamp,
  // and left.
  float sum = 0.0;
  float sum2 = 0.0;
  float reacting = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      vec4 raw = texelFetch(current, clamp(p + ivec2(x, y), ivec2(0), size - 1), 0);
      reacting += raw.a > 1.5 ? 1.0 : 0.0;
      if (x != 0 || y != 0) {
        float l = luma(max(raw.rgb, vec3(0.0)));
        sum += l;
        sum2 += l * l;
      }
    }
  }
  float mean = sum / 8.0;
  float spread = sqrt(max(sum2 / 8.0 - mean * mean, 0.0));
  float bright = luma(now);
  if (bright > 0.0 && bright < mean * LAMP) {
    now *= clamp(bright, mean - spread, mean + spread) / bright;
  }
  o_color = vec4(now, 1.0);

  // Where last frame's camera had it, less where it is with the nudge
  // undone, so what's still hasn't moved at all.
  vec2 uv = (vec2(p) + 0.5) / vec2(size);
  vec2 nudge = vec2(pc.params.x * 0.5, -pc.params.y * 0.5);
  vec4 moved = texelFetch(motion, p, 0);
  if (moved.a < 0.5) {
    float d = texelFetch(depth, p, 0).r;
    vec4 then = pc.reproject * vec4(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0, d, 1.0);
    vec2 was = then.xy / then.w;
    moved.xy = vec2(was.x * 0.5 + 0.5, 0.5 - was.y * 0.5) - uv;
  }
  o_moved = moved.xy + nudge;
  // A still surface reflecting something that moved.
  o_changing = 0.6 * clamp(reacting / 2.0, 0.0, 1.0);
}
