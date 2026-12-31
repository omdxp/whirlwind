// A whirlpool in the sea: the water drawn down in its middle and banked up
// round that, ridges winding in to it, foam along them, all of it turning.
// `whirl` is its middle along x and z, its radius and how strong it is, 0
// for none; `turned` how far round it's come, in radians.

// Ridges round it, how tightly they wind, and how deep it's drawn down,
// how far it's banked and how tall its ridges are, in shares of its radius.
const float WHIRL_ARMS = 3.0;
const float WHIRL_WINDS = 7.0;
const float WHIRL_DEEP = 0.26;
const float WHIRL_BANKED = 0.07;
const float WHIRL_RIDGES = 0.034;

// Where in its winding `off`, from its middle in radii, is.
float whirl_arm(vec2 off, float turned) {
  return WHIRL_ARMS * atan(off.y, off.x) + WHIRL_WINDS * log(length(off) + 0.12) + turned;
}

// How much of its ridges there is `q` radii out.
float whirl_share(float q) {
  return smoothstep(0.1, 0.45, q) * (1.0 - smoothstep(0.9, 2.6, q));
}

// How much higher the water stands at `at`.
float whirl_height(vec2 at, vec4 whirl, float turned) {
  if (whirl.w <= 0.0) {
    return 0.0;
  }
  vec2 off = (at - whirl.xy) / whirl.z;
  float q = length(off);
  if (q > 2.6) {
    return 0.0;
  }
  float bank = (q - 0.95) / 0.38;
  // Its ridges lean the way they turn, steep before and long behind.
  float arm = whirl_arm(off, turned);
  float ridge = sin(arm + 0.45 * sin(arm));
  return whirl.w * whirl.z * (
    WHIRL_BANKED * exp(-bank * bank)
    - WHIRL_DEEP * exp(-q * q * 5.0)
    + WHIRL_RIDGES * ridge * whirl_share(q)
  );
}

// How much it rises along x and z at `at`.
vec2 whirl_slope(vec2 at, vec4 whirl, float turned) {
  if (whirl.w <= 0.0 || length(at - whirl.xy) > whirl.z * 2.6) {
    return vec2(0.0);
  }
  float e = 0.012 * whirl.z;
  return vec2(
    whirl_height(at + vec2(e, 0.0), whirl, turned) - whirl_height(at - vec2(e, 0.0), whirl, turned),
    whirl_height(at + vec2(0.0, e), whirl, turned) - whirl_height(at - vec2(0.0, e), whirl, turned)
  ) / (2.0 * e);
}

// How thick foam is at `at`: along the backs of its ridges, and round
// where the water's drawn down.
float whirl_foam(vec2 at, vec4 whirl, float turned) {
  if (whirl.w <= 0.0) {
    return 0.0;
  }
  vec2 off = (at - whirl.xy) / whirl.z;
  float q = length(off);
  float along = smoothstep(0.1, 1.0, sin(whirl_arm(off, turned) - 0.5)) * whirl_share(q) * exp(-q * 0.35);
  float throat = exp(-(q - 0.22) * (q - 0.22) * 45.0);
  return whirl.w * (0.95 * along + 0.8 * throat);
}

// Where in the noise that breaks foam up `at` is: turned with the
// whirlpool, and drawn out along its ridges, as foam on them is torn into
// streaks. Whole numbers of it go round, so it meets itself.
vec2 whirl_streaks(vec2 at, vec4 whirl, float turned) {
  vec2 off = (at - whirl.xy) / whirl.z;
  float round = (atan(off.y, off.x) + turned / WHIRL_ARMS) / 6.2831853;
  return vec2(whirl_arm(off, turned) / 6.2831853 * 3.0, round * 2.0 + length(off) * 0.6);
}
