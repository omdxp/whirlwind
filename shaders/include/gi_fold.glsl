// What a light probe holds, folded in from the light it just gathered:
// first-order spherical harmonics, blended into what it held before so it
// settles rather than flickers, kept in the probes' buffer and written to
// the volume textures shading reads. Shared by the probes captured as cube
// faces and those traced with rays.
//
// Declares set 0's binding 1 (the probes) and binding 2 (the volumes).

#include "gi_levels.glsl"

struct Probe {
  vec4 sh[4];
  ivec4 at;
};

layout(set = 0, binding = 1) buffer Probes {
  Probe probes[];
};

layout(set = 0, binding = 2, rgba16f) uniform writeonly image3D volumes[4];

void write_volumes(ivec3 texel, vec4 v0, vec4 v1, vec4 v2, vec4 v3) {
  imageStore(volumes[0], texel, v0);
  imageStore(volumes[1], texel, v1);
  imageStore(volumes[2], texel, v2);
  imageStore(volumes[3], texel, v3);
}

// Writes what the probe at `texel` of `level` holds to the volumes, and to
// the slice at the level's other end when it's at one.
void show_probe(ivec3 texel, int level, ivec3 dims, vec4 v0, vec4 v1, vec4 v2, vec4 v3) {
  int first = level * (dims.z + 2) + 1;
  write_volumes(ivec3(texel.xy, first + texel.z), v0, v1, v2, v3);
  if (texel.z == 0) {
    write_volumes(ivec3(texel.xy, first + dims.z), v0, v1, v2, v3);
  }
  if (texel.z == dims.z - 1) {
    write_volumes(ivec3(texel.xy, first - 1), v0, v1, v2, v3);
  }
}

// Folds the light gathered at probe `at` (its grid position, and in w where
// it's kept) into it: `sh` the four sums of light times each harmonic,
// already scaled to the whole sphere, `behind` the share of the sphere seen
// from behind something, and `keep` how much of what it held for the same
// place stays. `dims` is how many probes each level has along x, y and z.
void fold_probe(ivec4 at, ivec3 dims, vec3 sh0, vec3 sh1, vec3 sh2, vec3 sh3, float behind, float keep) {
  uint slot = uint(at.w);
  ivec3 texel = ((at.xyz % dims) + dims) % dims;
  int level = level_of(at.w, dims);
  // Seeing much from behind, the probe is inside something: its light
  // would leak through, so it gives none.
  if (behind > 0.25) {
    probes[slot].at = ivec4(at.xyz, 2);
    show_probe(texel, level, dims, vec4(0.0), vec4(0.0, 0.0, 0.0, 1.0), vec4(0.0), vec4(0.0));
    return;
  }
  Probe before = probes[slot];
  bool same = before.at.w == 1 && before.at.xyz == at.xyz;
  float k = same ? keep : 0.0;
  probes[slot].sh[0] = vec4(mix(sh0, before.sh[0].rgb, k), 0.0);
  probes[slot].sh[1] = vec4(mix(sh1, before.sh[1].rgb, k), 0.0);
  probes[slot].sh[2] = vec4(mix(sh2, before.sh[2].rgb, k), 0.0);
  probes[slot].sh[3] = vec4(mix(sh3, before.sh[3].rgb, k), 0.0);
  probes[slot].at = ivec4(at.xyz, 1);
  show_probe(texel, level, dims, vec4(probes[slot].sh[0].rgb, 1.0), vec4(probes[slot].sh[1].rgb, 1.0),
    vec4(probes[slot].sh[2].rgb, 0.0), vec4(probes[slot].sh[3].rgb, 0.0));
}
