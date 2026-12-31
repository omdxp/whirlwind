#version 450
// Temporal anti-aliasing: this frame, drawn from a camera nudged a
// fraction of a pixel differently each frame, blended into the history
// of frames before it, found where each pixel was last frame from its
// depth, or from its motion where it moved on its own. The history is kept within the colours around the pixel now,
// so what moved or came into view doesn't smear.
layout(location = 0) in vec2 v_uv;

layout(set = 0, binding = 0) uniform sampler2D current;
layout(set = 0, binding = 1) uniform sampler2D depth;
layout(set = 0, binding = 2) uniform sampler2D history;
// How far what moved on its own was on screen last frame, from here,
// marked by its alpha; elsewhere the camera's movement alone says.
layout(set = 0, binding = 3) uniform sampler2D motion;

layout(push_constant) uniform Push {
  // From this frame's clip space to last frame's.
  mat4 reproject;
  // Whether there is a history to blend with, and how much of this frame
  // goes into it.
  vec4 params;
  // x 1 when the world was drawn smaller than the history, which this
  // pass then builds up to full size; y and z the camera's near and far
  // planes.
  vec4 upscale;
} pc;

layout(location = 0) out vec4 frag;

vec3 to_ycocg(vec3 c) {
  return vec3(
    0.25 * c.r + 0.5 * c.g + 0.25 * c.b,
    0.5 * c.r - 0.5 * c.b,
    -0.25 * c.r + 0.5 * c.g - 0.25 * c.b
  );
}

vec3 from_ycocg(vec3 c) {
  return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z);
}

// The history at `uv` through a Catmull-Rom filter, from five bilinear
// reads: sharper than one bilinear read, which blurs a little more every
// frame the camera moves.
vec3 history_at(vec2 uv) {
  vec2 size = vec2(textureSize(history, 0));
  vec2 at = uv * size;
  vec2 mid = floor(at - 0.5) + 0.5;
  vec2 f = at - mid;
  vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f));
  vec2 w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
  vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f));
  vec2 w3 = f * f * (-0.5 + 0.5 * f);
  vec2 w12 = w1 + w2;
  vec2 t0 = (mid - 1.0) / size;
  vec2 t3 = (mid + 2.0) / size;
  vec2 t12 = (mid + w2 / w12) / size;
  vec3 c = texture(history, vec2(t12.x, t0.y)).rgb * (w12.x * w0.y) +
    texture(history, vec2(t0.x, t12.y)).rgb * (w0.x * w12.y) +
    texture(history, vec2(t12.x, t12.y)).rgb * (w12.x * w12.y) +
    texture(history, vec2(t3.x, t12.y)).rgb * (w3.x * w12.y) +
    texture(history, vec2(t12.x, t3.y)).rgb * (w12.x * w3.y);
  float total = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y;
  return max(c / total, vec3(0.0));
}

// How far from the camera depth `d` is, in metres.
float distance_at(float d) {
  float n = pc.upscale.y;
  float f = pc.upscale.z;
  return n * f / max(f - d * (f - n), 1e-6);
}

float luma(vec3 c) {
  return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

void main() {
  ivec2 size = textureSize(current, 0);
  ivec2 out_size = textureSize(history, 0);
  // Where this pixel is in what was drawn: the same pixel, or, drawn
  // smaller, the point under it with this frame's nudge undone.
  vec2 uv = gl_FragCoord.xy / vec2(out_size);
  bool upscaled = pc.upscale.x > 0.5;
  if (upscaled) {
    uv += vec2(pc.params.z * 0.5, -pc.params.w * 0.5);
  }
  ivec2 p = upscaled ? clamp(ivec2(uv * vec2(size)), ivec2(0), size - 1) : ivec2(gl_FragCoord.xy);
  vec3 now = upscaled ? max(texture(current, uv).rgb, vec3(0.0)) : max(texelFetch(current, p, 0).rgb, vec3(0.0));
  // The history keeps this frame's depth in alpha, as one less it, whose
  // precision holds at every distance in half floats, for next frame's
  // surfaces to find what they reflect on screen.
  float kept = 1.0 - texelFetch(depth, p, 0).r;
  if (pc.params.x < 0.5) {
    frag = vec4(now, kept);
    return;
  }
  // The range of colours around this pixel now: within their extremes,
  // and within a standard deviation and a quarter of their mean, which
  // stays tight where the frame is noisy, as one ray a pixel leaves it.
  vec3 lo = vec3(1e9);
  vec3 hi = vec3(-1e9);
  vec3 sum = vec3(0.0);
  vec3 sum2 = vec3(0.0);
  // How many round it reflect something that moved, each one ray a pixel
  // that met it only now and then: counted over its neighbours, the
  // patch reflecting it clears evenly rather than in specks.
  float reacting = 0.0;
  // What's still goes only by what's still round it: something driving by is
  // no part of the wall it uncovers, whose last frame it was, and counted
  // it'd leave its edge behind on it, line after line.
  vec4 moved = texelFetch(motion, p, 0);
  bool still = moved.a < 0.5;
  float counted = 0.0;
  float nearest = 1e9;
  float farthest = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      ivec2 q = clamp(p + ivec2(x, y), ivec2(0), size - 1);
      vec4 raw = texelFetch(current, q, 0);
      reacting += raw.a > 1.5 ? 1.0 : 0.0;
      if (still && texelFetch(motion, q, 0).a >= 0.5) {
        continue;
      }
      float around = distance_at(texelFetch(depth, q, 0).r);
      nearest = min(nearest, around);
      farthest = max(farthest, around);
      counted += 1.0;
      vec3 c = to_ycocg(max(raw.rgb, vec3(0.0)));
      lo = min(lo, c);
      hi = max(hi, c);
      sum += c;
      sum2 += c * c;
    }
  }
  vec3 mean = sum / counted;
  vec3 spread = sqrt(max(sum2 / counted - mean * mean, vec3(0.0))) * 1.25;
  // A lone sample far brighter than those round it, a ray that happened
  // on a highlight, is brought down to them, so it doesn't flash.
  // They're judged without it: one bright enough would raise the mean and
  // the spread of them all so far that it passed.
  float bright = to_ycocg(now).x;
  float own = to_ycocg(max(texelFetch(current, p, 0).rgb, vec3(0.0))).x;
  float others = max(counted - 1.0, 1.0);
  float round_mean = (sum.x - own) / others;
  float round_spread = sqrt(max((sum2.x - own * own) / others - round_mean * round_mean, 0.0));
  float ceiling = round_mean + round_spread * 2.0;
  if (counted > 2.5 && bright > ceiling && bright > 0.0) {
    now *= ceiling / bright;
  }
  lo = max(lo, mean - spread);
  hi = min(hi, mean + spread);
  // Where this pixel was last frame: as its motion says, for something
  // that moved on its own; otherwise back to the world through its depth,
  // and on through last frame's camera.
  if (!upscaled) {
    uv = (vec2(p) + 0.5) / vec2(size);
  }
  vec2 was_uv = (vec2(p) + 0.5) / vec2(size) + moved.xy;
  float expected = -1.0;
  if (still) {
    float d = texelFetch(depth, p, 0).r;
    vec4 then = pc.reproject * vec4(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0, d, 1.0);
    vec2 was = then.xy / then.w;
    was_uv = vec2(was.x * 0.5 + 0.5, 0.5 - was.y * 0.5);
    expected = then.z / then.w;
  }
  if (any(lessThan(was_uv, vec2(0.0))) || any(greaterThan(was_uv, vec2(1.0)))) {
    frag = vec4(now, kept);
    return;
  }
  // A surface that wasn't where its history was, something nearer having
  // stood there last frame, has just come into view: its history is of
  // that other thing, which colour alone can't tell apart where the frame
  // is noisy, so it starts afresh. The history's alpha holds its depth.
  if (expected >= 0.0) {
    ivec2 hp = clamp(ivec2(was_uv * vec2(textureSize(history, 0))), ivec2(0), textureSize(history, 0) - 1);
    float then_depth = 1.0 - texelFetch(history, hp, 0).a;
    // Judged against every depth round the pixel, so an edge the camera's
    // nudge moves across from frame to frame keeps its history.
    float then_far = distance_at(then_depth);
    float moved_by = abs(distance_at(expected) - distance_at(texelFetch(depth, p, 0).r));
    if (then_far < nearest * 0.97 - 0.02 - moved_by || then_far > farthest * 1.03 + 0.02 + moved_by) {
      // Its first frame is one ray a pixel: the mean of those round it
      // shows less of that than the pixel alone, as what a car drives off
      // comes into view.
      frag = vec4(from_ycocg(mean), kept);
      return;
    }
  }
  vec3 before = to_ycocg(history_at(was_uv));
  before = from_ycocg(clamp(before, lo, hi));
  // Blended weighting each by how dark it is, so a bright pixel coming
  // and going doesn't flicker.
  // What moved on its own leans a little more on this frame, its history
  // being of a pose a frame old; not so much that one ray a pixel shows
  // through as speckle, the clamp above keeping old poses from trailing.
  float share = !still ? max(pc.params.y, 0.15) : pc.params.y;
  // A still surface whose reflection shows something moving keeps little
  // of a history that shows it where it was.
  share = max(share, mix(0.0, 0.5, clamp(reacting / 2.0, 0.0, 1.0)));
  float w_now = share / (1.0 + luma(now));
  float w_before = (1.0 - share) / (1.0 + luma(before));
  frag = vec4((now * w_now + before * w_before) / (w_now + w_before), kept);
}
