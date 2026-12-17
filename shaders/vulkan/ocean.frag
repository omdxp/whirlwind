#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#endif
// variant: RAY_QUERY
// The sea, shaded as any surface is, as `ocean_surface.glsl` makes it,
// with the normal each pixel's slopes give rather than its triangle's. So
// the sun glints off it, the sky and its clouds reflect in it, traced
// where the GPU can, and it takes the sun's shadows, the sky's light and
// fog as everything else does.
layout(location = 0) in vec3 v_world;
layout(location = 1) in vec2 v_uv;

#include "frame.glsl"
#include "sky.glsl"
#include "fog.glsl"
#include "gi.glsl"
#include "lights.glsl"
#define SURFACE_IMPLICIT_LOD
#include "surface.glsl"

// The clouds' fine Worley noise, from the frame's set, breaks foam up.
layout(set = 0, binding = 12) uniform sampler3D cloud_detail;

#include "ocean_surface.glsl"

layout(set = 2, binding = 0) uniform sampler2D waves;
layout(set = 2, binding = 1) uniform sampler2D wave_slopes;
layout(set = 2, binding = 2) uniform sampler2D slope_moments;

layout(location = 0) out vec4 frag;

void main() {
  vec3 n;
  vec3 base;
  float rough;
  // The slopes' spread at the detail the pixel's footprint covers by its
  // area: at a grazing view the footprint is long and thin, its long side
  // alone counting waves the pixel doesn't blend, its narrow side alone
  // leaving out the waves behind one another along the view.
  vec2 du = dFdx(v_uv);
  vec2 dv = dFdy(v_uv);
  vec2 narrow = (dot(du, du) < dot(dv, dv) ? du : dv);
  narrow = normalize(narrow + vec2(1e-12)) * sqrt(length(du) * length(dv));
  vec4 moments = textureGrad(slope_moments, v_uv, narrow, narrow);
  // Taken about the mean slope at that same detail, then moved to the
  // slope shaded with, so the spread is the moments' own.
  vec4 at_narrow = textureGrad(wave_slopes, v_uv, narrow, narrow);
  vec4 shaded = texture(wave_slopes, v_uv);
  vec2 m_narrow = vec2(at_narrow.x / (1.0 + at_narrow.z), at_narrow.y / (1.0 + at_narrow.w));
  vec2 m_shaded = vec2(shaded.x / (1.0 + shaded.z), shaded.y / (1.0 + shaded.w));
  // Up close, where a pixel spans less than a texel, blending texels
  // isn't slopes spreading within the pixel: a smooth wave's slopes spread
  // over a footprint about as its width squared.
  float across = length(narrow) * float(textureSize(wave_slopes, 0).x);
  vec2 spread = max(moments.xy - m_narrow * m_narrow, vec2(0.0)) * clamp(across * across, 0.0, 1.0);
  moments.xy = m_shaded * m_shaded + spread;
  ocean_surface(
    v_world,
    shaded,
    texture(waves, v_uv).w,
    moments,
    n,
    base,
    rough
  );
  Surface s;
  s.world = v_world;
  s.normal = n;
  s.uv = v_uv;
  s.world_dx = dFdx(v_world);
  s.world_dy = dFdy(v_world);
  s.uv_dx = dFdx(v_uv);
  s.uv_dy = dFdy(v_uv);
  s.base = vec4(base, 1.0);
  // Water already: rain doesn't wet it again.
  s.emissive = vec4(0.0, 0.0, 0.0, 1.0);
  s.params = vec4(0.0, rough, 1.0, 0.0);
  s.look = vec4(0.0);
  s.pixel = gl_FragCoord.xy;
  frag = shade_surface(s);
}
