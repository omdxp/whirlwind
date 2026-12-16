// Reflections traced through the scene's acceleration structure: one ray
// a pixel along a direction drawn from the surface's GGX lobe, a different
// one each frame, which anti-aliasing's blend of frames turns into the
// blur roughness gives. A ray that meets nothing sees the sky; one that
// meets a surface sees the light it gives back, as the light probes'
// rays see it: its diffuse colour lit by the sun where a ray reaches the
// sun from there and by the probes round it, what it glows with, and for
// a metal the sky it mirrors.
//
// Include after sun_shadow.glsl, gi.glsl and sky.glsl, with RAY_QUERY; the
// shader enables GL_EXT_buffer_reference and its uvec2 form.

// What a ray needs of each instance of the top level, in its order, as
// the light probes' rays read it: its diffuse colour with, in w, how
// metallic it is; what it glows with, with its roughness in w; and where
// its vertices (eight floats each, position first) and 32-bit indices are,
// as device addresses split in two.
struct TracedSurface {
  vec4 color;
  vec4 emissive;
  uvec4 geometry;
};

layout(std430, set = 0, binding = 9) readonly buffer TracedSurfaces {
  TracedSurface traced_surfaces[];
};

layout(buffer_reference, std430, buffer_reference_align = 4) readonly buffer ReflectFloats {
  float v[];
};

layout(buffer_reference, std430, buffer_reference_align = 4) readonly buffer ReflectIndices {
  uint i[];
};

// Surfaces this rough or smoother trace their reflections; rougher ones
// keep the sky's estimate, the two blended over the last stretch.
const float TRACED_ROUGHNESS = 0.5;

vec3 reflect_vertex(ReflectFloats vertices, uint v) {
  return vec3(vertices.v[v * 8u], vertices.v[v * 8u + 1u], vertices.v[v * 8u + 2u]);
}

// How much the traced reflection counts at roughness `rough`, from 1 for
// a mirror down to 0 past TRACED_ROUGHNESS.
float traced_share(float rough) {
  return 1.0 - smoothstep(TRACED_ROUGHNESS * 0.7, TRACED_ROUGHNESS, rough);
}

// A half-way vector drawn from the GGX distribution of normals about `n`
// for roughness `rough`, by two numbers from 0 to 1.
vec3 ggx_half(vec3 n, float rough, vec2 u) {
  float a = rough * rough;
  float phi = 2.0 * 3.14159265 * u.x;
  float cos_t = sqrt((1.0 - u.y) / (1.0 + (a * a - 1.0) * u.y));
  float sin_t = sqrt(max(0.0, 1.0 - cos_t * cos_t));
  vec3 up = abs(n.y) < 0.999 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
  vec3 t = normalize(cross(up, n));
  vec3 b = cross(n, t);
  return normalize(t * (cos(phi) * sin_t) + b * (sin(phi) * sin_t) + n * cos_t);
}

// The light reflected toward the eye along `v` from `world`, with shading
// normal `n`, geometric normal `geometric` and roughness `rough`, seen by
// one ray this frame at `pixel`.
vec3 traced_reflection(vec3 world, vec3 geometric, vec3 n, vec3 v, float rough, vec2 pixel) {
  vec2 u = vec2(pixel_noise(pixel, frame.trace.y), pixel_noise(pixel + vec2(37.0, 17.0), frame.trace.y));
  vec3 h = ggx_half(n, rough, u);
  vec3 dir = reflect(-v, h);
  // A direction drawn under the surface is no reflection: take the mirror.
  if (dot(dir, geometric) <= 0.0) {
    dir = reflect(-v, n);
    if (dot(dir, geometric) <= 0.0) {
      return sky_irradiance(n);
    }
  }
  vec3 origin = off_surface(world, geometric);
  rayQueryEXT q;
  rayQueryInitializeEXT(q, scene, gl_RayFlagsOpaqueEXT, 0xFF, origin, 0.0, dir, 1e6);
  while (rayQueryProceedEXT(q)) {
  }
  if (rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT) {
    return sky_color(dir);
  }
  float dist = rayQueryGetIntersectionTEXT(q, true);
  TracedSurface hit = traced_surfaces[rayQueryGetIntersectionInstanceIdEXT(q, true)];
  uint prim = rayQueryGetIntersectionPrimitiveIndexEXT(q, true);
  ReflectIndices indices = ReflectIndices(hit.geometry.zw);
  ReflectFloats vertices = ReflectFloats(hit.geometry.xy);
  vec3 pa = reflect_vertex(vertices, indices.i[prim * 3u]);
  vec3 pb = reflect_vertex(vertices, indices.i[prim * 3u + 1u]);
  vec3 pc = reflect_vertex(vertices, indices.i[prim * 3u + 2u]);
  // The triangle's own normal, taken to the world by the inverse transpose
  // of its instance's transform, facing back up the ray.
  mat4x3 to_object = rayQueryGetIntersectionWorldToObjectEXT(q, true);
  vec3 nrm = normalize(cross(pb - pa, pc - pa) * mat3(to_object));
  if (dot(nrm, dir) > 0.0) {
    nrm = -nrm;
  }
  vec3 p = origin + dir * dist;
  float metallic = hit.color.a;
  vec3 diffuse = hit.color.rgb * (1.0 - metallic);
  vec3 sun = toward_sun();
  float nl = max(dot(nrm, sun), 0.0);
  // Off the surface by a little more the further away it is, as a float's
  // precision there falls.
  float reaches = nl > 0.0 ? sky_visible(p + nrm * max(1e-3, dist * 1e-4), sun, 0.0) : 0.0;
  vec3 around = sky_irradiance(nrm);
  if (frame.gi_grid.w != 0) {
    around = probes_light(p, nrm, around);
  }
  vec3 mirrored = hit.color.rgb * metallic * sky_color(reflect(dir, nrm));
  return diffuse / 3.14159265 * frame.light_color.rgb * nl * reaches + diffuse * around + mirrored +
    hit.emissive.rgb;
}
