#version 450
#extension GL_GOOGLE_include_directive : require
// The fog volume over the world: at each pixel, the light the fog
// scatters toward the eye in front of what's there, and the share of
// what's there that gets through, read from the volume at the pixel's
// depth, blended between the eight froxels round it. The pipeline adds
// the light onto the world scaled by that share.

#include "frame.glsl"

layout(std430, set = 1, binding = 0) readonly buffer Froxels {
  uvec2 fog_froxels[];
};
layout(set = 1, binding = 1) uniform sampler2D depth;

layout(push_constant) uniform Push {
  uvec4 grid;
  vec4 params;
} pc;

#include "fog_volume.glsl"

layout(location = 0) out vec4 frag;

// What the volume holds at froxel column `xy` up to the far side of slice
// `z`; before the first slice, nothing is in the way.
vec4 froxel(ivec2 xy, int z) {
  if (z < 0) {
    return vec4(0.0, 0.0, 0.0, 1.0);
  }
  return fog_unpack(fog_froxels[fog_index(uvec3(xy, z), pc.grid.xyz)]);
}

void main() {
  ivec2 p = ivec2(gl_FragCoord.xy);
  vec2 uv = gl_FragCoord.xy / vec2(textureSize(depth, 0));
  float d = texelFetch(depth, p, 0).r;
  vec4 w = frame.inv_view_proj * vec4(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0, d, 1.0);
  float t = dot(w.xyz / w.w - frame.eye.xyz, frame.view_dir.xyz);
  ivec3 size = ivec3(pc.grid.xyz);
  // Froxel z holds the sum up to boundary z + 1, so the boundary at this
  // depth is read a slice before it, and the eye at -1.
  float fz = clamp(fog_slice_at(max(t, 0.0), float(size.z), pc.params.x, pc.params.y), 0.0, float(size.z)) - 1.0;
  vec2 fxy = clamp(uv * vec2(size.xy) - 0.5, vec2(0.0), vec2(size.xy - 1));
  ivec2 a = ivec2(floor(fxy));
  ivec2 b = min(a + 1, size.xy - 1);
  vec2 f = fxy - vec2(a);
  int z0 = int(floor(fz));
  int z1 = min(z0 + 1, size.z - 1);
  // How far through the slice: by the fog passed in it, not the distance,
  // so what stands on the ground has all the fog above it however deep
  // the slice it's in.
  float s0 = fog_slice_depth(float(z0 + 1), float(size.z), pc.params.x, pc.params.y);
  float s1 = fog_slice_depth(float(z0 + 2), float(size.z), pc.params.x, pc.params.y);
  float along = clamp((t - s0) / max(s1 - s0, 1e-4), 0.0, 1.0);
  float rise = (w.y / w.w - frame.eye.y) / max(t, 1e-3);
  float y0 = frame.eye.y + rise * s0;
  float y1 = frame.eye.y + rise * s1;
  float whole = fog_mean(y0, y1, max(frame.fog.y, 0.0));
  float passed = along * fog_mean(y0, mix(y0, y1, along), max(frame.fog.y, 0.0));
  float fzf = whole > 1e-9 ? clamp(passed / whole, 0.0, 1.0) : along;
  vec4 near = mix(
    mix(froxel(a, z0), froxel(ivec2(b.x, a.y), z0), f.x),
    mix(froxel(ivec2(a.x, b.y), z0), froxel(b, z0), f.x),
    f.y
  );
  vec4 farther = mix(
    mix(froxel(a, z1), froxel(ivec2(b.x, a.y), z1), f.x),
    mix(froxel(ivec2(a.x, b.y), z1), froxel(b, z1), f.x),
    f.y
  );
  frag = mix(near, farther, fzf);
}
