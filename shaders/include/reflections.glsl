// Reflections and diffuse light traced through the scene's acceleration
// structure: one ray a pixel along a direction drawn from the surface's
// GGX lobe, or by the cosine for its diffuse light, a different one each
// frame, which anti-aliasing's blend of frames turns into the blur
// roughness gives or the average a diffuse surface takes. A ray that meets nothing sees the sky; one that
// meets a surface sees the light it gives back, as the light probes'
// rays see it: its diffuse colour lit by the sun where a ray reaches the
// sun from there and by the probes round it, what it glows with, and for
// a metal the sky it mirrors.
//
// Include after sun_shadow.glsl, gi.glsl and sky.glsl, with RAY_QUERY; the
// shader enables GL_EXT_buffer_reference and its uvec2 form.

#include "traced_bindings.glsl"

// A half-way vector drawn from the GGX normals about `n` that face `v`,
// for roughness `rough`, by two numbers from 0 to 1: so few reflect `v`
// under the surface, even seen edge on, that the mirror can stand in for
// those. Dupuy and Benyoub, "Sampling Visible GGX Normals with Spherical
// Caps", 2023.
vec3 ggx_visible_half(vec3 n, vec3 v, float rough, vec2 u) {
  float a = rough * rough;
  vec3 up = abs(n.y) < 0.999 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
  vec3 t = normalize(cross(up, n));
  vec3 b = cross(n, t);
  vec3 local_v = vec3(dot(v, t), dot(v, b), dot(v, n));
  vec3 stretched = normalize(vec3(local_v.xy * a, max(local_v.z, 1e-4)));
  float phi = 2.0 * 3.14159265 * u.x;
  float z = (1.0 - u.y) * (1.0 + stretched.z) - stretched.z;
  float sin_t = sqrt(clamp(1.0 - z * z, 0.0, 1.0));
  vec3 cap = vec3(sin_t * cos(phi), sin_t * sin(phi), z) + stretched;
  vec3 h = normalize(vec3(cap.xy * a, max(cap.z, 0.0)));
  return normalize(t * h.x + b * h.y + n * h.z);
}

// Metres ground's surfaces repeat over.
const float GROUND_TILE = 3.0;

// Whether what the last ray traced met moved since last frame.
bool traced_moved = false;

// What a ray from `origin` along `dir` meets within `reach`: false where it meets
// nothing, else the surface, where it was met and how far along, and its
// own normal, taken to the world by the inverse transpose of its
// instance's transform, facing back up the ray.
bool traced_hit(vec3 origin, vec3 dir, float reach, out TracedSurface hit, out vec3 p, out vec3 nrm, out float dist, out vec2 uv, out float texels) {
  rayQueryEXT q;
  rayQueryInitializeEXT(q, scene, gl_RayFlagsOpaqueEXT, 0xFF, origin, 0.0, dir, reach);
  while (rayQueryProceedEXT(q)) {
  }
  if (rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT) {
    traced_moved = false;
    return false;
  }
  dist = rayQueryGetIntersectionTEXT(q, true);
  hit = traced_surfaces[rayQueryGetIntersectionInstanceIdEXT(q, true)];
  traced_moved = hit.glow.w > 1.5;
  uint prim = rayQueryGetIntersectionPrimitiveIndexEXT(q, true);
  ReflectIndices indices = ReflectIndices(hit.geometry.zw);
  ReflectFloats vertices = ReflectFloats(hit.geometry.xy);
  uint ia = indices.i[prim * 3u];
  uint ib = indices.i[prim * 3u + 1u];
  uint ic = indices.i[prim * 3u + 2u];
  vec3 pa = reflect_vertex(vertices, ia);
  vec3 pb = reflect_vertex(vertices, ib);
  vec3 pc = reflect_vertex(vertices, ic);
  vec2 ta = reflect_uv(vertices, ia);
  vec2 tb = reflect_uv(vertices, ib);
  vec2 tc = reflect_uv(vertices, ic);
  vec2 bary = rayQueryGetIntersectionBarycentricsEXT(q, true);
  uv = ta * (1.0 - bary.x - bary.y) + tb * bary.x + tc * bary.y;
  // How many of a texture's widths the hit's texture coordinates move by
  // a metre, from the triangle's area in each.
  vec2 du = tb - ta;
  vec2 dv = tc - ta;
  float uv_area = abs(du.x * dv.y - du.y * dv.x);
  float area = length(cross(pb - pa, pc - pa));
  texels = sqrt(uv_area / max(area, 1e-12));
  mat4x3 to_object = rayQueryGetIntersectionWorldToObjectEXT(q, true);
  nrm = normalize(cross(pb - pa, pc - pa) * mat3(to_object));
  if (dot(nrm, dir) > 0.0) {
    nrm = -nrm;
  }
  p = origin + dir * dist;
  // Ground is laid over the world by where it lies, not by its texture
  // coordinates, which hold how its two surfaces mix; so is what's worn
  // where its metalness, below 0, says it's laid.
  if (abs(hit.material.w - 8.0) < 0.5 || (abs(hit.material.w - 11.0) < 0.5 && (int(0.5 - hit.color.a) & 4) != 0)) {
    uv = p.xz / GROUND_TILE;
    texels = 1.0 / GROUND_TILE;
  }
  return true;
}

// Texture `which` of a material's, the first at `first`, at `uv`, blurred
// to what a pixel spans `dist` away where coordinates move `texels`
// textures' widths a metre.
vec4 ray_texture(uint first, uint which, vec2 uv, float dist, float texels) {
  uint slot = min(first + which, TRACED_TEXTURES - 1u);
  float size = float(textureSize(ray_textures[nonuniformEXT(slot)], 0).x);
  float footprint = dist * 2.0 / frame.screen.y;
  float lod = log2(max(footprint * texels * size, 1.0));
  return textureLod(ray_textures[nonuniformEXT(slot)], uv, lod);
}

// The light surface `hit` gives back along `dir` from `p`, facing `nrm`,
// `dist` from where it was seen, at texture coordinates `uv` moving
// `texels` a metre, lit by the sun where a ray reaches it and from all
// round by `around`, as a diffuse surface takes light. Its colour,
// metalness and glow are read from its textures, as the path tracer reads
// them; the sea's slots hold its waves, so it takes its colour as it is.
vec3 hit_light(TracedSurface hit, vec3 p, vec3 nrm, vec3 dir, float dist, vec2 uv, float texels, vec3 around) {
  vec3 color = hit.albedo.rgb;
  float metallic = hit.albedo.a;
  vec3 glow = hit.glow.rgb;
  if (abs(hit.material.w - 1.0) > 0.5) {
    uint first = uint(hit.material.x);
    color = hit.color.rgb * ray_texture(first, 0u, uv, dist, texels).rgb;
    metallic = clamp(hit.color.a * ray_texture(first, 1u, uv, dist, texels).b, 0.0, 1.0);
    glow = hit.emissive.rgb * ray_texture(first, 3u, uv, dist, texels).rgb;
  }
  if (abs(hit.material.w - 1.0) > 0.5 && abs(hit.material.w - 2.0) > 0.5) {
    color = season_met(color, p, nrm, hit.material.w, hit.look, uv);
  }
  vec3 diffuse = color * (1.0 - metallic);
  vec3 sun = toward_sun();
  float nl = max(dot(nrm, sun), 0.0);
  // Off the surface by a little more the further away it is, as a float's
  // precision there falls.
  float reaches = nl > 0.0 ? sky_visible(p + nrm * max(1e-3, dist * 1e-4), sun, 0.0) * cloud_shadow(p) : 0.0;
  vec3 mirrored = color * metallic * sky_color(reflect(dir, nrm));
  return diffuse / 3.14159265 * frame.light_color.rgb * nl * reaches + diffuse * around + mirrored + glow;
}

// The light from all round at `p`, facing `nrm`, as the probes have it
// where they're on, the sky's otherwise.
vec3 probes_around(vec3 p, vec3 nrm) {
  vec3 around = sky_irradiance(nrm);
  if (frame.gi_grid.w != 0) {
    around = probes_light(p, nrm, around);
  }
  return around;
}

// A direction drawn by the cosine about `n` from `u1` and `u2`.
vec3 cosine_dir(vec3 n, float u1, float u2) {
  vec3 up = abs(n.y) < 0.999 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
  vec3 t = normalize(cross(up, n));
  vec3 b = cross(n, t);
  float r = sqrt(u1);
  float phi = 6.2831853 * u2;
  return normalize(t * (r * cos(phi)) + b * (r * sin(phi)) + n * sqrt(max(0.0, 1.0 - u1)));
}

// The light arriving at `origin` from along `dir`: the sky, without the
// sun's disk, where the ray meets nothing, else what the surface it meets
// gives back toward it, lit from all round by the probes.
vec3 traced_light(vec3 origin, vec3 dir) {
  TracedSurface hit;
  vec3 p;
  vec3 nrm;
  float dist;
  vec2 uv;
  float texels;
  if (!traced_hit(origin, dir, 1e6, hit, p, nrm, dist, uv, texels)) {
    return sky_light(dir);
  }
  return hit_light(hit, p, nrm, dir, dist, uv, texels, probes_around(p, nrm));
}

// `c` brought down to no brighter than `most`: one ray a pixel that
// happens on a lamp or a bright patch of sky would otherwise leave a
// lone white dot no blend of frames can average out.
vec3 ray_clamped(vec3 c, float most) {
  float bright = max(c.r, max(c.g, c.b));
  return bright > most ? c * (most / bright) : c;
}

// As `traced_light`, but what the ray meets is lit from all round by a
// ray of its own, drawn by the cosine at `pixel` this frame, the probes
// lighting what that one meets: what's close by and in shade stays as
// dark as it is, where the probes nearby see more of the sky.
vec3 traced_light_twice(vec3 origin, vec3 dir, vec2 pixel) {
  TracedSurface hit;
  vec3 p;
  vec3 nrm;
  float dist;
  vec2 uv;
  float texels;
  if (!traced_hit(origin, dir, 1e6, hit, p, nrm, dist, uv, texels)) {
    return sky_light(dir);
  }
  // Whether the first ray met something that moved, not the second.
  bool moved = traced_moved;
  vec2 u = pixel_noise(pixel, frame.trace.y, 1);
  vec3 around = traced_light(p + nrm * max(1e-3, dist * 1e-4), cosine_dir(nrm, u.x, u.y));
  traced_moved = moved;
  if (moved) {
    // Its reflection starts afresh every frame: a ray that happened on a
    // lamp would be a white dot there, and gone again the next.
    vec3 usual = probes_around(p, nrm);
    around = ray_clamped(around, 1.5 * max(usual.r, max(usual.g, usual.b)));
  }
  return hit_light(hit, p, nrm, dir, dist, uv, texels, around);
}

// The light reflected toward the eye along `v` from `world`, with shading
// normal `n`, geometric normal `geometric` and roughness `rough`, seen by
// one ray this frame at `pixel`; what it meets lit by a second ray, or by
// the probes alone when `steady`.
// `ray` tells apart those of a pixel that sends several.
vec3 traced_reflection(vec3 world, vec3 geometric, vec3 n, vec3 v, float rough, vec2 pixel, bool steady, int ray) {
  vec2 u = fract(pixel_noise(pixel, frame.trace.y, 0) + float(ray) * vec2(0.6180340, 0.3247180));
  vec3 h = ggx_visible_half(n, v, rough, u);
  vec3 dir = reflect(-v, h);
  // A direction drawn under the surface is no reflection: take the mirror.
  if (dot(dir, geometric) <= 0.0) {
    dir = reflect(-v, n);
    if (dot(dir, geometric) <= 0.0) {
      return sky_irradiance(n);
    }
  }
  // A mirror keeps its bright reflections; the rougher a surface, the
  // more a bright sample is noise rather than what it shows.
  // What has little history to settle a second ray in, as what moves,
  // has what it reflects lit by the probes alone.
  vec3 origin = off_surface(world, geometric);
  vec3 seen = steady ? traced_light(origin, dir) : traced_light_twice(origin, dir, pixel);
  return ray_clamped(seen, mix(24.0, 2.0, sqrt(rough)));
}

// How far a diffuse ray's own hit is taken, in metres, and from where it
// starts handing over to the probes.
const float NEAR_REACH = 4.0;
const float NEAR_FADE = 2.5;

// The light arriving at `world` from all round, facing `n` with geometric
// normal `geometric`, as a diffuse surface takes it: one ray the way `u`
// picks, drawn by the cosine about `n`, which anti-aliasing's blend of
// frames averages, its mean the irradiance over pi. Only what's close by
// is traced, the ray going no further: past a few metres, or into the
// sky, it takes what the probes round there hold along it, `lobes`.
// One ray a pixel sees the sky or a wall down the street by turns, which
// no blend of frames settles on a bright surface in shade; the probes'
// light changes smoothly from one direction to the next. The ray keeps
// what they're too coarse for: a step's riser, the wall beside a doorway.
vec3 traced_diffuse_near(vec3 world, vec3 geometric, vec3 n, vec2 u, Lobes lobes) {
  vec3 dir = cosine_dir(n, u.x, u.y);
  if (dot(dir, geometric) <= 0.0) {
    dir = geometric;
  }
  vec3 far = lobes_along(lobes, dir);
  TracedSurface hit;
  vec3 p;
  vec3 nrm;
  float dist;
  vec2 uv;
  float texels;
  if (!traced_hit(off_surface(world, geometric), dir, NEAR_REACH, hit, p, nrm, dist, uv, texels)) {
    return far;
  }
  vec3 near = ray_clamped(hit_light(hit, p, nrm, dir, dist, uv, texels, probes_around(p, nrm)), 3.0);
  return mix(near, far, smoothstep(NEAR_FADE, NEAR_REACH, dist));
}
