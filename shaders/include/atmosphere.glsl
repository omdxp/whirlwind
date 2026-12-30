// Earth's atmosphere, as `src/whirlwind/render/atmosphere.fn` has it on the CPU:
// air that scatters blue more than red (Rayleigh), haze that scatters all
// colours alike and mostly forward (Mie), and ozone that absorbs, each
// thinning with height. Lengths are in kilometres. Following Hillaire, "A
// Scalable and Production Ready Sky and Atmosphere Rendering Technique"
// (2020): what the air lets through from any height toward any angle is
// worked out once into a table, as is the light scattered more than once;
// the sky seen from the camera is gathered into a third every frame.

const float GROUND_KM = 6360.0;
const float TOP_KM = 6460.0;
const vec3 RAYLEIGH_SCATTERING = vec3(0.005802, 0.013558, 0.0331);
const float RAYLEIGH_HEIGHT_KM = 8.0;
const float MIE_SCATTERING = 0.003996;
const float MIE_EXTINCTION = 0.00444;
const float MIE_HEIGHT_KM = 1.2;
// How much haze scatters forward, -1 to 1.
const float MIE_FORWARD = 0.8;
const vec3 OZONE_ABSORPTION = vec3(0.00065, 0.001881, 0.000085);
const float OZONE_MIDDLE_KM = 25.0;
const float OZONE_HALF_WIDTH_KM = 15.0;
// How much light the ground below gives back, for light scattered more
// than once.
const vec3 GROUND_ALBEDO = vec3(0.3);

// The tables' sizes: what gets through, by height and angle; light
// scattered more than once, by height and the sun's angle; and the sky
// from the camera, round the horizon and from below to straight up.
const uint TRANSMITTANCE_W = 256u;
const uint TRANSMITTANCE_H = 64u;
const uint MULTI_W = 32u;
const uint MULTI_H = 32u;
const uint SKY_VIEW_W = 192u;
const uint SKY_VIEW_H = 108u;
// After the sky's own texels, its buffer holds the light from the sky
// above and from the ground, then the sky with its clouds, laid out the
// same, then the clouds' shadows round the camera: a square of texels,
// so many kilometres across, its first texel's corner held to whole texels
// so the shadows don't crawl as the camera moves; then the whole sky,
// ground and clouds included, blurred over a cone for rough surfaces to
// reflect, laid out as the sky's own but smaller.
const uint SKY_CLOUDY_AT = SKY_VIEW_W * SKY_VIEW_H + 2u;
const uint SKY_SHADOW_AT = SKY_CLOUDY_AT + SKY_VIEW_W * SKY_VIEW_H;
const uint CLOUD_SHADOW_SIZE = 128u;
const float CLOUD_SHADOW_KM = 20.0;
const uint SKY_BLUR_AT = SKY_SHADOW_AT + CLOUD_SHADOW_SIZE * CLOUD_SHADOW_SIZE;
const uint SKY_BLUR_W = 48u;
const uint SKY_BLUR_H = 27u;

vec2 cloud_shadow_corner(vec2 eye_xz_km) {
  float texel = CLOUD_SHADOW_KM / float(CLOUD_SHADOW_SIZE);
  return floor(eye_xz_km / texel) * texel - CLOUD_SHADOW_KM * 0.5;
}

const float ATMOSPHERE_PI = 3.14159265;

// How thick the air, the haze and the ozone are at `km` up, each 1 at its
// thickest.
vec3 densities(float km) {
  float h = max(km, 0.0);
  return vec3(
    exp(-h / RAYLEIGH_HEIGHT_KM),
    exp(-h / MIE_HEIGHT_KM),
    max(0.0, 1.0 - abs(km - OZONE_MIDDLE_KM) / OZONE_HALF_WIDTH_KM)
  );
}

vec3 extinction(vec3 d) {
  return RAYLEIGH_SCATTERING * d.x + vec3(MIE_EXTINCTION * d.y) + OZONE_ABSORPTION * d.z;
}

// How far along a ray from `r` from the planet's middle, leaving at
// `mu` from straight up, it crosses a sphere of `radius`; -1 when it
// doesn't.
float sphere_distance(float r, float mu, float radius) {
  float b = r * mu;
  float c = r * r - radius * radius;
  float disc = b * b - c;
  if (disc < 0.0) {
    return -1.0;
  }
  float s = sqrt(disc);
  float far = -b + s;
  float near = -b - s;
  if (near > 0.0) {
    return near;
  }
  return far > 0.0 ? far : -1.0;
}

// Whether a ray from `r` at `mu` meets the ground.
bool meets_ground(float r, float mu) {
  return mu < 0.0 && r * r * (mu * mu - 1.0) + GROUND_KM * GROUND_KM >= 0.0;
}

// The table of what gets through is laid out with the angle across, from
// straight down to straight up, and the height down it, packed closer
// near the ground where the air changes fastest.
vec2 transmittance_uv(float r, float mu) {
  float h = clamp((r - GROUND_KM) / (TOP_KM - GROUND_KM), 0.0, 1.0);
  return vec2(mu * 0.5 + 0.5, sqrt(h));
}

void transmittance_from_uv(vec2 uv, out float r, out float mu) {
  mu = uv.x * 2.0 - 1.0;
  r = GROUND_KM + uv.y * uv.y * (TOP_KM - GROUND_KM);
}

// Rayleigh's phase function, and Cornette and Shanks's for haze, for light
// turned through an angle with cosine `c`.
float rayleigh_phase(float c) {
  return 3.0 / (16.0 * ATMOSPHERE_PI) * (1.0 + c * c);
}

float mie_phase(float c) {
  float g = MIE_FORWARD;
  float k = 3.0 / (8.0 * ATMOSPHERE_PI) * (1.0 - g * g) / (2.0 + g * g);
  return k * (1.0 + c * c) / pow(1.0 + g * g - 2.0 * g * c, 1.5);
}

// The sky from the camera is laid out round the horizon across, from the
// x axis, and from straight down to straight up down it, packed closer
// near the horizon, where the sky changes fastest.
vec2 sky_view_uv(vec3 d) {
  float elevation = asin(clamp(d.y, -1.0, 1.0));
  float v = 0.5 + 0.5 * sign(elevation) * sqrt(abs(elevation) / (ATMOSPHERE_PI * 0.5));
  float u = atan(d.z, d.x) / (2.0 * ATMOSPHERE_PI) + 0.5;
  return vec2(u, v);
}

vec3 sky_view_direction(vec2 uv) {
  float a = (uv.y - 0.5) * 2.0;
  float elevation = sign(a) * a * a * ATMOSPHERE_PI * 0.5;
  float azimuth = (uv.x - 0.5) * 2.0 * ATMOSPHERE_PI;
  return vec3(cos(elevation) * cos(azimuth), sin(elevation), cos(elevation) * sin(azimuth));
}
