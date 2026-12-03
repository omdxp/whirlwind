// The virtual geometry pool every virtual mesh lives in, as descriptor
// set 2: its clusters, each cluster's triangle corners as vertex numbers,
// and the vertices; then the clusters picked this frame, as which copy
// and which cluster, the indirect draws drawing them (those seen last
// frame, drawn first, then those found only after, then those each shadow
// cascade sees), this frame's copies
// of virtual meshes, and a bit per cluster of each copy saying whether it
// was seen last frame; then where each page of clusters is loaded, and
// the frame each page was last wanted and last drawn from. Only the
// culling shader writes; define `CULLING` before including it there.
#ifdef CULLING
#define PICKED_ACCESS
#else
#define PICKED_ACCESS readonly
#endif

struct VCluster {
  // The sphere around its triangles, and the way they face with how far
  // any strays from it (above 1 when too far to cull by).
  vec4 bounds;
  vec4 cone;
  // Its error and its parent's, each over its own sphere.
  vec4 self_sphere;
  vec4 parent_sphere;
  vec4 errors;
  // Where its corners start in its page, how many triangles it has, its
  // page, and the page of the clusters it was made from (`NO_PAGE` at
  // full detail).
  uvec4 meta;
};

// A copy of a virtual mesh: its instance in the frame's instance buffer,
// its clusters in the pool, and where its clusters' bits start in
// `seen`, or `NO_BITS`.
struct VCopy {
  uint instance;
  uint first_cluster;
  uint cluster_count;
  uint first_bit;
};

const uint NO_BITS = 0xFFFFFFFFu;
const uint NO_PAGE = 0xFFFFFFFFu;

struct DrawCommand {
  uint vertex_count;
  uint instance_count;
  uint first_vertex;
  uint first_instance;
};

layout(std430, set = 2, binding = 0) readonly buffer Clusters {
  VCluster clusters[];
};
layout(std430, set = 2, binding = 1) readonly buffer Corners {
  uint corners[];
};
// Position, normal and texture coordinates, eight floats a vertex.
layout(std430, set = 2, binding = 2) readonly buffer Vertices {
  float vertices[];
};
layout(std430, set = 2, binding = 3) PICKED_ACCESS buffer Picked {
  uvec2 picked[];
};
layout(std430, set = 2, binding = 4) PICKED_ACCESS buffer PickedDraws {
  DrawCommand draws[5];
};
layout(std430, set = 2, binding = 5) readonly buffer Copies {
  VCopy copies[];
};
layout(std430, set = 2, binding = 6) PICKED_ACCESS buffer Seen {
  uint seen[];
};
// Each page's first corner and first vertex in the pool, `NO_PAGE` while
// it isn't loaded.
layout(std430, set = 2, binding = 7) readonly buffer Pages {
  uvec2 pages[];
};
layout(std430, set = 2, binding = 8) PICKED_ACCESS buffer Wanted {
  uint wanted[];
};
layout(std430, set = 2, binding = 9) PICKED_ACCESS buffer Used {
  uint used[];
};
// What the culling shader goes over: runs of up to 64 clusters, as a copy
// and the first cluster of the run, a table each for the camera and each
// shadow cascade. Clusters a copy can't need aren't in any run.
layout(std430, set = 2, binding = 10) readonly buffer Chunks {
  uvec2 chunks[];
};

// The pool vertex at corner `k` of cluster `c`, which must be loaded.
uint corner_vertex(VCluster c, uint k) {
  uvec2 at = pages[c.meta.z];
  return at.y + corners[at.x + c.meta.x + k];
}
