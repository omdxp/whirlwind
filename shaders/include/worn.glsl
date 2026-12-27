// What's been built and stood out in the weather: walls, roofs, roads and
// paving, one surface with a second come over it where rain, damp and
// feet have worn it. On walls the second rises with the damp from the
// ground and shows where the first has come away, and rain runs down in
// streaks; on what's flat it lies in patches; on roofs moss gathers. No
// two walls wear alike, as it all goes by where in the world they stand.
//
// Include after ground.glsl. The layers and the second surface's tint are
// where ground's are; which of its ways a surface wears, `WORN_` flags
// added up, is in its metalness, below 0, as none of it's metal.

// Its texture's v is 1 less half its height over the ground, in metres.
const int WORN_RISES = 1;
// It's a pattern, bricks or tiles or setts, not to be cut into patches.
const int WORN_PATTERNED = 2;
// It's laid over the world by where it lies, and its texture coordinates
// say how worn it is, 0 to 1, and how much dirt has gathered on it.
const int WORN_LAID = 4;
// What's come over it grows out of its joints and lies in its hollows,
// its stones or tiles standing out of it.
const int WORN_JOINTS = 8;

// Metres the second surface repeats over.
const float WORN_METRES = 2.4;
// What gathers in gutters and at the foot of walls.
const vec3 WORN_DIRT = vec3(0.075, 0.062, 0.045);

void worn_surface(Surface s, vec3 geometric, out vec3 color, out vec3 n, inout float rough) {
  int ways = int(0.5 - s.params.x);
  bool rises = (ways & WORN_RISES) != 0;
  bool patterned = (ways & WORN_PATTERNED) != 0;
  bool laid = (ways & WORN_LAID) != 0;
  bool joints = (ways & WORN_JOINTS) != 0;
  float away = length(s.world - frame.eye.xyz);
  float far = smoothstep(8.0, 70.0, away);
  float flat_on = smoothstep(0.86, 0.97, geometric.y);
  float level = length(geometric.xz);
  float upright = smoothstep(0.86, 0.97, level);
  // Metres across the surface and up it.
  vec3 along = level > 1e-3 ? vec3(-geometric.z, 0.0, geometric.x) / level : vec3(1.0, 0.0, 0.0);
  vec3 up = cross(along, geometric);
  up = up.y < 0.0 ? -up : up;
  vec2 q = flat_on > 0.5 ? s.world.xz : vec2(dot(s.world, along), s.world.y / max(level, 0.2));
  float over_ground = rises ? (1.0 - s.uv.y) * 2.0 : 9.0;

  float broad = weather_noise(q * 0.21 + 3.1);
  float middle = weather_noise(q * 0.83 + 11.7);
  float small = weather_noise(q * 3.3 + 29.3);
  float marks = broad * 0.5 + middle * 0.32 + small * 0.18;
  // Some places are kept better than others.
  float kept = weather_noise(s.world.xz * 0.045 + 71.0);

  // The surface as it was made.
  vec2 at = laid ? s.world.xz / GROUND_METRES : s.uv;
  vec2 dx = laid ? s.world_dx.xz / GROUND_METRES : s.uv_dx;
  vec2 dy = laid ? s.world_dy.xz / GROUND_METRES : s.uv_dy;
  float layer = max(s.look.x, 0.0);
  Laid first;
  if (patterned) {
    first.color = textureGrad(base_tex, vec3(at, layer), dx, dy);
    first.bend = textureGrad(normal_tex, vec3(at, layer), dx, dy).xyz * 2.0 - 1.0;
  } else {
    first = ground_layer(layer, at, dx, dy, laid ? far : 0.0, joints ? 3.0 : 5.0);
  }
  vec3 t;
  vec3 b;
  if (laid) {
    t = normalize(vec3(1.0, 0.0, 0.0) - geometric * geometric.x);
    b = cross(geometric, t);
  } else {
    uv_frame(s, geometric, t, b);
    float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
    t *= scale;
    b *= scale;
  }
  first.bend.xy *= s.params.z;
  n = s.params.w > 0.5 ? mat3(t, b, geometric) * first.bend : geometric;
  color = first.color.rgb * s.base.rgb;

  // Where the second has come over it.
  float w;
  if (laid) {
    w = smoothstep(0.42, 0.58, clamp(s.uv.x, 0.0, 1.0) + (marks - 0.5) * 0.9);
  } else if (upright > 0.5) {
    float damp = exp(-max(over_ground, 0.0) / 0.55);
    w = smoothstep(0.64, 0.72, marks + 0.16 * (kept - 0.5) + 0.34 * damp);
  } else {
    w = smoothstep(0.6, 0.74, marks + 0.2 * (kept - 0.5));
  }
  if (w > 0.0) {
    vec2 to = vec2(1.0, -1.0) / WORN_METRES;
    vec2 q_dx = flat_on > 0.5 ? s.world_dx.xz : vec2(dot(s.world_dx, along), s.world_dx.y / max(level, 0.2));
    vec2 q_dy = flat_on > 0.5 ? s.world_dy.xz : vec2(dot(s.world_dy, along), s.world_dy.y / max(level, 0.2));
    Laid second = ground_layer(max(s.look.z, 0.0), q * to, q_dx * to, q_dy * to, far, 5.0);
    if (joints) {
      // By how low the stone lies there, higher where more has grown.
      float filled = (laid ? 0.42 : 0.62) * w * (0.75 + 0.5 * small);
      w = 1.0 - smoothstep(filled - 0.09, filled + 0.05, first.color.a + 0.12 * (1.0 - second.color.a));
    } else {
      w = smoothstep(0.3, 0.7, w + (second.color.a - first.color.a) * 1.6 * w * (1.0 - w));
    }
    vec3 across = flat_on > 0.5 ? vec3(1.0, 0.0, 0.0) : along;
    across = normalize(across - geometric * dot(across, geometric));
    vec3 bent = mat3(across, flat_on > 0.5 ? cross(geometric, across) : up, geometric) * second.bend;
    color = mix(color, second.color.rgb * s.emissive.rgb, w);
    n = mix(n, bent, w);
    rough = mix(rough, s.look.w, w);
  }
  n = normalize(n);

  // Lighter and darker, warmer and colder, as nothing out of doors stays
  // one colour.
  color *= 0.78 + 0.44 * (broad * 0.45 + middle * 0.3 + small * 0.25);
  color *= mix(vec3(1.05, 1.0, 0.93), vec3(0.95, 1.0, 1.04), weather_noise(q * 0.37 + 53.0));
  if (upright > 0.5) {
    // What rain has carried down it.
    float run = weather_noise(vec2(q.x * 2.7, q.y * 0.13)) * 0.6 + weather_noise(vec2(q.x * 8.3, q.y * 0.4)) * 0.4;
    color *= 1.0 - 0.34 * smoothstep(0.5, 0.85, run) * (0.45 + 0.9 * kept);
    float splashed = exp(-max(over_ground, 0.0) / 0.3) * (0.35 + 0.8 * middle);
    color = mix(color, WORN_DIRT * 1.6, clamp(splashed, 0.0, 0.75) * 0.7);
  }
  if (laid) {
    float dirt = clamp(s.uv.y, 0.0, 1.0) * (0.35 + 0.9 * middle);
    color = mix(color, WORN_DIRT, clamp(dirt, 0.0, 0.8));
    rough = mix(rough, 0.95, clamp(dirt, 0.0, 0.8));
    // Dark spots where oil has dripped and gum's been trodden in.
    float spots = smoothstep(0.83, 0.93, weather_noise(q * 1.9 + 91.0)) * (0.3 + 0.7 * small);
    color *= 1.0 - 0.38 * spots;
  }
  rough = clamp(rough + 0.16 * (small - 0.5), 0.04, 1.0);
}
