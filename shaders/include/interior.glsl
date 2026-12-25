// Rooms behind windows, drawn without any geometry: the view ray is
// followed past the glass into a box room laid on the facade's own grid,
// `params.x` wide, `params.y` high and `params.z` deep, and the wall,
// floor or ceiling it meets is shaded there, so rooms keep their depth as
// the eye moves. Each room's own number picks its wallpaper, floor,
// furniture against its back wall, and whether its light is on, which
// more are as the sun goes down.
//
// Include after frame.glsl.
#ifndef INTERIOR_GLSL
#define INTERIOR_GLSL

float room_hash(vec3 p) {
  p = fract(p * vec3(0.1031, 0.1030, 0.0973));
  p += dot(p, p.yxz + 33.33);
  return fract((p.x + p.y) * p.z);
}

// The light leaving the room seen at `world` on glass facing `n`, looked
// at along `along`, from the eye toward the glass.
vec3 room_seen(vec3 world, vec3 n, vec3 along, vec4 params) {
  vec3 up = vec3(0.0, 1.0, 0.0);
  vec3 across = normalize(cross(up, n));
  float wide = max(params.x, 0.5);
  float high = max(params.y, 0.5);
  float deep = max(params.z, 0.5);
  float a = dot(world, across);
  float b = world.y;
  vec3 d = vec3(dot(along, across), along.y, -dot(along, n));
  if (d.z <= 1e-4) {
    return vec3(0.0);
  }
  vec2 cell = floor(vec2(a / wide, b / high));
  vec2 at = vec2(a - cell.x * wide, b - cell.y * high);
  // The nearest of the side walls, the floor or ceiling, and the back.
  float tx = ((d.x > 0.0 ? wide : 0.0) - at.x) / (abs(d.x) > 1e-5 ? d.x : 1e-5);
  float ty = ((d.y > 0.0 ? high : 0.0) - at.y) / (abs(d.y) > 1e-5 ? d.y : 1e-5);
  float tz = deep / d.z;
  float t = min(tz, min(abs(tx), abs(ty)));
  vec3 hit = vec3(at + d.xy * t, d.z * t);
  float facade = floor(dot(world, n) + 0.5);
  float seed = room_hash(vec3(cell, facade));
  float seed2 = room_hash(vec3(cell.yx + 17.0, facade * 3.0));
  // Wallpapers of a few warm and pale tones, a planked floor, a pale
  // ceiling.
  vec3 wall = mix(vec3(0.62, 0.52, 0.42), vec3(0.42, 0.48, 0.5), seed);
  wall = mix(wall, vec3(0.7, 0.62, 0.5), step(0.7, seed2));
  vec3 colour;
  if (t == tz) {
    colour = wall;
    // Furniture against the back wall: a dark low shape, a picture above.
    float x = hit.x / wide;
    float y = hit.y / high;
    float left = 0.15 + 0.3 * seed2;
    if (x > left && x < left + 0.4 && y < 0.3 + 0.15 * seed) {
      colour = vec3(0.12, 0.09, 0.07) * (0.7 + 0.6 * seed);
    } else if (abs(x - 0.7 + 0.2 * seed) < 0.1 && abs(y - 0.6) < 0.08) {
      colour = vec3(0.3, 0.22, 0.15);
    }
  } else if (t == abs(ty)) {
    if (d.y < 0.0) {
      float plank = fract(hit.z * 4.0 + floor(hit.x * 0.8) * 0.37);
      colour = vec3(0.32, 0.2, 0.12) * (0.75 + 0.25 * step(0.08, plank)) * (0.8 + 0.4 * seed2);
    } else {
      colour = vec3(0.78, 0.76, 0.72);
    }
  } else {
    colour = wall * 0.9;
  }
  // The room's light, hung from the middle of its ceiling, falling off
  // to the walls; lit in more rooms as the sun sets.
  float sun_height = -normalize(frame.light_dir.xyz).y;
  float evening = smoothstep(0.3, -0.02, sun_height);
  float on = step(1.0 - mix(0.06, 0.38, evening), room_hash(vec3(cell * 1.7, facade + 5.0)));
  vec3 lamp = vec3(wide * 0.5, high * 0.92, deep * 0.5);
  float near = 1.0 / (1.0 + 0.35 * dot(hit - lamp, hit - lamp));
  vec3 warm = mix(vec3(1.0, 0.78, 0.5), vec3(1.0, 0.88, 0.72), seed2);
  vec3 lit = colour * (warm * near * 0.75 * on + vec3(0.03, 0.033, 0.036));
  // Curtains drawn in from the edges of some windows, glowing when the
  // light behind them is on.
  float curtain = step(0.55, seed) * smoothstep(0.16, 0.2, abs(at.x / wide - 0.5));
  vec3 fabric = mix(vec3(0.6, 0.5, 0.38), vec3(0.45, 0.2, 0.18), seed2);
  return mix(lit, fabric * (warm * 0.35 * on + vec3(0.03)), curtain);
}

#endif
