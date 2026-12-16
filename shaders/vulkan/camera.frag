#version 450
// What a physical camera does to the frame before it's exposed: depth of
// field, everything not at the focus distance spread over the circle of
// confusion its aperture gives, gathered from a disc about each pixel; and
// motion blur, the frame smeared along how far the camera moved while the
// shutter was open. Samples from behind a pixel count only as far as its
// own blur reaches, so a sharp foreground keeps its edge against a blurred
// background.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(set = 0, binding = 1) uniform sampler2D depth;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // From this frame's clip space to the last's, for how the camera moved.
  mat4 reproject;
  // The blur's radius in pixels for each unit of |distance - focus| over
  // distance; the focus distance, metres; the largest radius, pixels; and
  // the share of the frame's motion the shutter was open for.
  vec4 lens;
  // The camera's near and far planes, metres, and the frame's size in
  // pixels.
  vec4 clip;
} pc;

const float GOLDEN = 2.39996323;
const int SAMPLES = 32;

// How far from the camera the depth `d` is, in metres.
float distance_at(float d) {
  float near = pc.clip.x;
  float far = pc.clip.y;
  return near * far / (far - d * (far - near));
}

// The blur's radius at `z` metres away, in pixels.
float blur_radius(float z) {
  return min(pc.lens.x * abs(z - pc.lens.y) / max(z, 1e-3), pc.lens.z);
}

void main() {
  vec2 pixel = 1.0 / pc.clip.zw;
  float d = texture(depth, v_uv).r;
  float z = distance_at(d);
  float radius = blur_radius(z);
  // Where this point was last frame, for the camera's motion.
  vec4 now = vec4(v_uv.x * 2.0 - 1.0, (1.0 - v_uv.y) * 2.0 - 1.0, d, 1.0);
  vec4 before = pc.reproject * now;
  vec2 was = vec2(before.x / before.w * 0.5 + 0.5, 0.5 - before.y / before.w * 0.5);
  vec2 smear = (v_uv - was) * pc.lens.w;
  vec3 sum = texture(scene, v_uv).rgb;
  float weight = 1.0;
  if (radius < 0.5 && dot(smear, smear) * dot(pc.clip.zw, pc.clip.zw) < 1.0) {
    frag = vec4(sum, 1.0);
    return;
  }
  for (int i = 1; i < SAMPLES; i++) {
    // A point of a disc as big as the largest blur nearby could be, spread
    // evenly over it, and along the smear.
    float r = sqrt(float(i) / float(SAMPLES));
    float a = float(i) * GOLDEN;
    vec2 disc = vec2(cos(a), sin(a)) * r * pc.lens.z;
    float t = float(i) / float(SAMPLES - 1) - 0.5;
    vec2 at = v_uv + disc * pixel + smear * t;
    float sz = distance_at(texture(depth, at).r);
    float sr = blur_radius(sz);
    // A sample spreads over this pixel when its own blur reaches it; one
    // behind spreads only as far as this pixel's blur.
    float reach = sz > z ? min(sr, radius) : sr;
    float w = clamp(reach - length(disc) + 1.0, 0.0, 1.0);
    // Along the smear, every sample counts.
    w = max(w, length(smear) > 0.0 && length(disc) < 1.0 ? 1.0 : 0.0);
    sum += texture(scene, at).rgb * w;
    weight += w;
  }
  frag = vec4(sum / weight, 1.0);
}
