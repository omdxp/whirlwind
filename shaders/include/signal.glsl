// A picture sent over the air as its signal goes: rows slip sideways,
// blocks stick where they were, colours part, then snow comes over it.
// `lost` runs from 0, clear, to 1, all but gone.

float signal_random(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
  q += dot(q, q.yzx + 33.33);
  return fract((q.x + q.y) * q.z);
}

// How bad it is just now: it comes in bursts, closer together the more
// is lost.
float signal_burst(float lost, float seconds) {
  float beat = floor(seconds * 9.0);
  float now = signal_random(vec2(beat, 3.0));
  float next = signal_random(vec2(beat + 1.0, 3.0));
  float swell = mix(now, next, fract(seconds * 9.0));
  return lost * mix(smoothstep(1.0 - lost, 1.0, swell), 1.0, lost * lost);
}

// Where in the picture `uv` is taken from.
vec2 signal_slip(vec2 uv, float burst, float seconds) {
  float frame = floor(seconds * 24.0);
  // A few bands of rows, each slipped by its own.
  float band = floor(uv.y * 18.0 + signal_random(vec2(frame, 1.0)) * 18.0);
  float slips = signal_random(vec2(band, frame));
  uv.x += (slips - 0.5) * step(1.0 - burst * 0.7, signal_random(vec2(band, frame + 7.0))) * 0.16 * burst;
  // Each row's own small tremble.
  uv.x += (signal_random(vec2(floor(uv.y * 540.0), frame)) - 0.5) * 0.006 * burst;
  // Blocks shown from somewhere near.
  vec2 block = floor(uv * vec2(40.0, 22.0));
  vec2 stuck = vec2(signal_random(block + floor(seconds * 7.0)), signal_random(block.yx + floor(seconds * 7.0) + 5.0));
  uv += (stuck - 0.5) * 0.09 * step(1.0 - burst * 0.35, stuck.x) * burst;
  return clamp(uv, vec2(0.0), vec2(1.0));
}

// The shown colour `c` at `uv` under it.
vec3 signal_snow(vec3 c, vec2 uv, vec2 size, float lost, float burst, float seconds) {
  float grey = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(c, vec3(grey), lost * 0.65);
  vec2 grain = floor(uv * size / max(size.y / 540.0, 1.0));
  float snow = signal_random(grain + fract(seconds) * 517.0);
  c = mix(c, vec3(snow), clamp(burst * 0.45 + lost * 0.08, 0.0, 0.85));
  // The tube's lines, and a bar rolling up it.
  c *= 1.0 - lost * 0.16 * (0.5 + 0.5 * sin(uv.y * 540.0 * 3.14159));
  float bar = fract(uv.y + seconds * 0.23);
  return c * (1.0 - lost * 0.3 * smoothstep(0.0, 0.08, bar) * (1.0 - smoothstep(0.08, 0.2, bar)));
}
