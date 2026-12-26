// Clouds: a layer of them between CLOUD_BOTTOM_KM and CLOUD_TOP_KM above
// the ground, after Schneider's clouds for Horizon Zero Dawn ("The
// Real-Time Volumetric Cloudscapes of Horizon Zero Dawn", 2015). Their
// shapes come from two tiling volumes of noise: Perlin-Worley and Worley
// at three sizes for the shape, Worley for the detail eaten out of its
// edges. How much of the sky they cover is the weather's, varied across
// the sky by the shape noise at a far larger size, and they round off at
// the bottom and thin toward the top as cumulus do. Lit by the sun, through
// the cloud between it and each point, scattered mostly forward, with a
// little light scattered more than once, and by the sky above. Lengths are
// in kilometres.
//
// Include after atmosphere.glsl, with `cloud_shape` and `cloud_detail`,
// the two volumes, already declared.

const float CLOUD_BOTTOM_KM = 1.5;
const float CLOUD_TOP_KM = 4.0;
// The size across which the shape and detail noise repeat, and the
// weather's.
const float CLOUD_SHAPE_KM = 14.0;
const float CLOUD_DETAIL_KM = 0.35;
const float CLOUD_WEATHER_KM = 60.0;
// How much light a cloud at its thickest takes out, per kilometre.
const float CLOUD_DENSITY = 40.0;
// How far a ray goes looking for clouds, and how far off clouds fade
// into the haze between.
const float CLOUD_REACH_KM = 80.0;
const float CLOUD_HAZE_KM = 45.0;

const float CLOUD_PI = 3.14159265;

float cloud_remap(float v, float lo, float hi, float a, float b) {
  return a + (v - lo) / max(hi - lo, 1e-5) * (b - a);
}

// How much cloud there is at `p`, x and z across the world shifted by the
// wind and y the height above the ground, as extinction per kilometre;
// `coverage` from 0, clear, to 1, overcast. `detailed` eats the edges out
// with the detail noise, which light marched toward the sun can do
// without.
float cloud_density(vec3 p, float coverage, bool detailed) {
  float h = (p.y - CLOUD_BOTTOM_KM) / (CLOUD_TOP_KM - CLOUD_BOTTOM_KM);
  if (h <= 0.0 || h >= 1.0 || coverage <= 0.0) {
    return 0.0;
  }
  // The weather: more cloud here, less there.
  float weather = textureLod(cloud_shape, vec3(p.xz / CLOUD_WEATHER_KM, 0.37).xzy, 0.0).g;
  float cover = clamp(coverage * 1.15 + (weather - 0.5) * 0.5, 0.0, 1.0);
  if (cover <= 0.0) {
    return 0.0;
  }
  vec4 s = textureLod(cloud_shape, p / vec3(CLOUD_SHAPE_KM, CLOUD_SHAPE_KM * 0.35, CLOUD_SHAPE_KM), 0.0);
  float worley = s.g * 0.625 + s.b * 0.25 + s.a * 0.125;
  // The Perlin-Worley billows over Worley's cells, stretched from the
  // narrow range the two blended fall in (0.48 to 0.7 but for a hundredth
  // of the volume) to 0 to 1, about as often above a half as below; then
  // rounded at the bottom and thinning toward the top.
  float blended = clamp((s.r * 0.55 + worley * 0.45 - 0.48) / 0.22, 0.0, 1.0);
  float shaped = blended * smoothstep(0.0, 0.08, h) * smoothstep(1.0, 0.45, h);
  // Where it rises above what the cover leaves clear, there's cloud.
  float base = clamp((shaped - (1.0 - cover)) / max(cover, 0.15), 0.0, 1.0);
  if (base <= 0.0) {
    return 0.0;
  }
  if (detailed) {
    vec3 d = textureLod(cloud_detail, p / CLOUD_DETAIL_KM, 0.0).rgb;
    float fine = d.r * 0.625 + d.g * 0.25 + d.b * 0.125;
    // Wispy at the bottom, billowing higher up.
    float erode = mix(fine, 1.0 - fine, clamp(h * 4.0, 0.0, 1.0));
    base = cloud_remap(base, erode * 0.5, 1.0, 0.0, 1.0);
  }
  return max(base, 0.0) * CLOUD_DENSITY;
}

// The cloud at `p` as seen `t` kilometres from the eye: close by, a finer
// noise tears its edges into the wisps and holes that stream past when
// flying through it, fading out with distance where they'd only shimmer.
float cloud_density_near(vec3 p, float coverage, float t) {
  float density = cloud_density(p, coverage, true);
  float near = exp(-t / 0.5);
  if (density <= 0.0 || near < 0.02) {
    return density;
  }
  vec3 d = textureLod(cloud_detail, p / 0.045, 0.0).rgb;
  vec3 e = textureLod(cloud_detail, p / 0.012 + vec3(0.31, 0.17, 0.53), 0.0).rgb;
  float fine = (d.r * 0.625 + d.g * 0.25 + d.b * 0.125) * 0.7 + (e.r * 0.625 + e.g * 0.25) * 0.3;
  float base = density / CLOUD_DENSITY;
  base = cloud_remap(base, fine * 0.55 * near, 1.0, 0.0, 1.0);
  return max(base, 0.0) * CLOUD_DENSITY;
}

float cloud_hg(float c, float g) {
  float d = 1.0 + g * g - 2.0 * g * c;
  return (1.0 - g * g) / (4.0 * CLOUD_PI * d * sqrt(d));
}

// Clouds scatter mostly forward, by `g`, so they glow round the sun, with
// a little light thrown back.
float cloud_phase(float c, float g) {
  return mix(cloud_hg(c, g), cloud_hg(c, -0.25 * g), 0.25);
}

// The sun's light a point in a cloud scatters toward the eye, per unit of
// it, `depth` deep in cloud toward the sun, the eye `c` off the sun's way:
// light scattered once, then by octaves, as Wrenninge et al. ("Oz: The
// Great and Volumetric", 2013) and Hillaire (2016) approximate light
// scattered many times, each weaker, reaching deeper and spread wider;
// and deep in, light diffused through, falling off as one over the depth,
// as through any thick layer that scatters far more than it absorbs.
float cloud_sunlit(float depth, float c) {
  float lit = 0.0;
  float a = 1.0;
  float b = 1.0;
  float g = 0.8;
  for (int i = 0; i < 4; i++) {
    lit += a * cloud_phase(c, g) * exp(-depth * b);
    a *= 0.7;
    b *= 0.35;
    g *= 0.5;
  }
  // And what a thick cloud gives back out of the many times it scatters
  // the light, wherever the eye is: about four fifths of what falls on
  // it, spread evenly, so a cloud seen from above with the sun behind is
  // white as one is, not lit only by the little scattered back at once.
  float diffused = 0.16 * exp(-0.12 * depth);
  return lit + diffused + 3.0 / (4.0 * CLOUD_PI) * (1.0 - exp(-0.3 * depth)) / (1.0 + 0.3 * depth);
}

// How much cloud the sun's light passes through on its way to `p`, as
// optical depth, in six steps growing apart.
float cloud_sun_depth(vec3 p, vec3 sun, float coverage) {
  float depth = 0.0;
  float t = 0.0;
  float step_km = 0.06;
  for (int i = 0; i < 6; i++) {
    t += step_km;
    depth += cloud_density(p + sun * t, coverage, false) * step_km;
    step_km *= 1.8;
  }
  return depth;
}

// The light the clouds give along `dir` from a camera `eye_km` above the
// ground, `shift` the world's x and z under it in kilometres, wind
// included, and in w how much of the clear sky still shows: where they
// leave it, and where they're far enough that the haze in front of them
// looks like it. `through` is how much of what's behind them truly gets
// through, as the sun's disk does. Lit by
// `sun_light` from `sun` and by the sky's light `above`, the weather's
// `coverage`. A step every quarter kilometre of the layer crossed, at
// least `steps` and at most twice as many, the first a share `jitter` of
// one in.
vec4 clouds_along(
  float eye_km,
  vec2 shift,
  vec3 dir,
  vec3 sun,
  vec3 sun_light,
  vec3 above,
  float coverage,
  float jitter,
  int steps,
  out float through
) {
  through = 1.0;
  if (coverage <= 0.0) {
    return vec4(0.0, 0.0, 0.0, 1.0);
  }
  float r = GROUND_KM + max(eye_km, 0.001);
  float mu = dir.y;
  float bottom = GROUND_KM + CLOUD_BOTTOM_KM;
  float top = GROUND_KM + CLOUD_TOP_KM;
  float t0 = 0.0;
  float t1 = 0.0;
  if (r < bottom) {
    // Below the layer: up into it, unless the ground comes first.
    if (meets_ground(r, mu)) {
      return vec4(0.0, 0.0, 0.0, 1.0);
    }
    t0 = sphere_distance(r, mu, bottom);
    t1 = sphere_distance(r, mu, top);
  } else if (r < top) {
    // In it: out through the top, or the bottom going down.
    float down = sphere_distance(r, mu, bottom);
    t1 = mu < 0.0 && down > 0.0 ? down : sphere_distance(r, mu, top);
  } else {
    t0 = sphere_distance(r, mu, top);
    float down = sphere_distance(r, mu, bottom);
    t1 = down > 0.0 ? down : t0 + (top - bottom) * 2.0;
  }
  if (t0 < 0.0 || t1 <= t0) {
    return vec4(0.0, 0.0, 0.0, 1.0);
  }
  t1 = min(t1, t0 + CLOUD_REACH_KM);
  // In the layer, or about to enter it, steps start a metre or so apart
  // and stretch out cubically, so the cloud right round the eye is seen in
  // the detail it's flown through in, the distant in coarse strides.
#ifdef CLOUDS_FAR_ONLY
  bool close = false;
#else
  bool close = t0 < 0.4;
#endif
  if (close) {
    t1 = min(t1, t0 + 30.0);
  }
  int count = close ? steps * 3 : clamp(int((t1 - t0) / 0.25), steps, steps * 2);
  float dt = (t1 - t0) / float(count);
  float turn = dot(dir, sun);
  vec3 origin = vec3(0.0, r, 0.0);
  vec3 light = vec3(0.0);
  // What the clouds hide of the clear sky, distant ones less, the haze in
  // front of them looking like it.
  float hidden = 0.0;
  for (int i = 0; i < count; i++) {
    float t = t0 + (float(i) + jitter) * dt;
    if (close) {
      float u = (float(i) + jitter) / float(count);
      float v = (float(i) + 1.0 + jitter) / float(count);
      t = t0 + (t1 - t0) * u * u * u;
      dt = (t1 - t0) * (v * v * v - u * u * u);
    }
    vec3 at = origin + dir * t;
    vec3 p = vec3(at.x + shift.x, length(at) - GROUND_KM, at.z + shift.y);
#ifdef CLOUDS_FAR_ONLY
    float density = cloud_density(p, coverage, true);
#else
    float density = cloud_density_near(p, coverage, t);
#endif
    if (density > 0.0) {
      float depth = cloud_sun_depth(p, sun, coverage);
      float sunlit = cloud_sunlit(depth, turn);
      // The sky's light, darker low in the cloud and deep in it, where more
      // of the sky is cloud.
      float h = (p.y - CLOUD_BOTTOM_KM) / (CLOUD_TOP_KM - CLOUD_BOTTOM_KM);
      vec3 scatter = sun_light * sunlit + above * mix(0.35, 1.0, h) * exp(-0.05 * depth);
      // Further clouds fade into the haze in front of them: what they give
      // and what they hide both thin with distance.
      float haze = exp(-t / CLOUD_HAZE_KM);
      float step_through = exp(-density * dt);
      float taken = through * (1.0 - step_through) * haze;
      light += scatter * taken;
      hidden += taken;
      through *= step_through;
      if (through < 0.01) {
        break;
      }
    }
  }
  return vec4(light, 1.0 - hidden);
}

// How much of the sun's light gets through the clouds to the ground at
// `x`, `z` across the world in kilometres, wind included.
float cloud_shadow_at(vec2 xz, vec3 sun, float coverage) {
  if (sun.y <= 0.0) {
    return 1.0;
  }
  // From the bottom of the layer to its top along the sun, in twelve
  // steps.
  vec3 start = vec3(xz.x, 0.0, xz.y) + sun * (CLOUD_BOTTOM_KM / sun.y);
  float reach = (CLOUD_TOP_KM - CLOUD_BOTTOM_KM) / sun.y;
  float dt = min(reach, 12.0) / 12.0;
  float depth = 0.0;
  for (int i = 0; i < 12; i++) {
    depth += cloud_density(start + sun * ((float(i) + 0.5) * dt), coverage, false) * dt;
  }
  // Light scattered on through the cloud many times falls off far slower
  // than what goes straight through, so even a thick cloud's shadow keeps
  // some of the sun, and its edge fades rather than cuts.
  float through = max(exp(-depth), 0.55 * exp(-0.12 * depth));
  return mix(0.28, 1.0, through);
}
