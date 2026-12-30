// The frame's uniform block every 3D shader reads: the camera, the sun,
// the sky's colors, and the sun's shadow cascades.
layout(set = 0, binding = 0) uniform Frame {
  mat4 view_proj;
  // Clip space back to the world, for the sky.
  mat4 inv_view_proj;
  vec4 eye;
  // The way the sun's light travels, and its color and brightness.
  vec4 light_dir;
  vec4 light_color;
  // The sky straight up, at the horizon, and the ground below it.
  vec4 zenith;
  vec4 horizon;
  vec4 ground;
  // Each shadow cascade's view from the light, where each ends along the
  // camera's view, and which way the camera looks.
  mat4 light_vp[3];
  vec4 cascade_ends;
  vec4 view_dir;
  // The camera's view and its projection's inverse, the frame's size in
  // pixels and the camera's near and far planes, and how many point
  // lights there are, with y 1 while the light probes are captured.
  mat4 view;
  mat4 inv_proj;
  vec4 screen;
  uvec4 light_info;
  // Fog: how thick it is at height zero, per metre, and how fast it thins
  // going up, per metre; no fog at zero thickness. z is 1 when the fog is
  // drawn through a volume afterwards rather than over each surface.
  vec4 fog;
  // Light probes: how many along x, y and z, with w 1 when they light the
  // world; and how far apart they are, in x, with, while a probe is
  // captured, where it is in yzw.
  ivec4 gi_grid;
  vec4 gi_params;
  // Last frame's camera, unnudged, to find where something that moved
  // since was then.
  mat4 prev_view_proj;
  // Ray-traced shadows: the sun's angular radius, in radians, and the
  // frame's number, which moves where on the sun each pixel's ray goes.
  vec4 trace;
  // The sky drawn from the atmosphere rather than the colours above: the
  // sun's light above the air in rgb, and 1 in w when it's on, 2 with the
  // stars out.
  vec4 atmosphere;
  // Clouds in that sky: how much of it they cover, from 0 to 1; where the
  // camera is across the world under them, x and z in kilometres, the
  // wind's drift added; and 1 in w when they're on.
  vec4 clouds;
  // Rain: how hard it falls, 0 to 1, how wet what it falls on is, 0 to 1,
  // the seconds it has fallen, for drops and ripples, and the level of the
  // river nothing under gathers puddles.
  vec4 weather;
  // Flowing water: the seconds it has flowed.
  vec4 water;
  // Reflection probes: each box's low corner, with w 1 once it's
  // captured; its high corner; and where it was captured from.
  vec4 reflect_lo[4];
  vec4 reflect_hi[4];
  vec4 reflect_at[4];
  // The wind over the ground, metres a second along x and z over ten, and
  // the seconds it has blown and those since last frame.
  vec4 wind;
  // The season: the height, in metres, snow lies down to, far over all
  // there is where there's none; how far broad leaves have turned, how
  // many are down, and how far spring is out, 0 to 1 each.
  vec4 season;
  // What's coming down but rain, 0 to 1 each: snow, leaves and petals; and
  // how many fallen leaves lie about.
  vec4 falls;
  // How far the camera has come since last frame, and the share of the time
  // between them the shutter's open.
  vec4 passing;
  // How far, in metres along x and z, the wind has carried what drifts in
  // it: what it blows is moved by this, for how hard it blows changes.
  vec4 blown;
  // A whirlpool in the sea: its middle along x and z, its radius and how
  // strong it is, 0 for none; and in `whirling` how far round it's turned.
  vec4 whirl;
  vec4 whirling;
  // How much the picture is given: how far shadows are looked for, in
  // metres; the roughest surface tracing what it reflects; 1 for what that
  // meets to be lit by a ray of its own; and how much light bouncing close
  // by is traced, 0 for none to 3.
  vec4 quality;
} frame;
