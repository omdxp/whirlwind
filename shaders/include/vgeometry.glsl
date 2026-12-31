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
  // Its error and its parent's, each over its own sphere, and the most
  // its surface may be from the full detail.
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
// Set in a cluster's triangle count when its page has too many vertices
// to number in an expanded index, so it's always drawn the plain way.
const uint NO_EXPAND = 0x80000000u;
// An expanded index: the picked cluster's slot, then the vertex's
// number in its page, in this many bits.
const uint PAGE_VERTEX_BITS = 10u;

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

// The lists clusters are picked into: the camera's two phases, then one a
// shadow cascade.
const uint PHASE_COUNT = 5u;

// Expanding picked clusters into one index list a phase, drawn with one
// indexed draw so vertices shared by triangles are shaded once: how many
// indices are written so far, and each phase's first index, clusters
// left to the plain draw for want of room, clusters picked, and clusters
// picked for the compute rasterizer instead, listed in `picked` from
// `software_list(phase)`.
struct ExpandPhase {
  uint start;
  uint fallback;
  uint picked;
  uint software;
};
layout(std430, set = 2, binding = 11) PICKED_ACCESS buffer Expansion {
  uint index_total;
  uint expand_pad0;
  uint expand_pad1;
  uint expand_pad2;
  ExpandPhase phases[PHASE_COUNT];
};
layout(std430, set = 2, binding = 12) PICKED_ACCESS buffer Indices {
  uint indices[];
};
struct IndexedDraw {
  uint index_count;
  uint instance_count;
  uint first_index;
  int vertex_offset;
  uint first_instance;
};
layout(std430, set = 2, binding = 13) PICKED_ACCESS buffer IndexedDraws {
  IndexedDraw indexed[PHASE_COUNT];
};
layout(std430, set = 2, binding = 14) PICKED_ACCESS buffer DispatchArgs {
  uint dispatch_args[];
};

// The visibility buffer, a pixel a word of 64 bits: its depth's bits
// above, then which triangle is nearest there; all ones where nothing is.
// A triangle drawn from the expanded list is its first index over three;
// one drawn the plain way has the top bit set, then its cluster's slot
// among the picked, then its number in the cluster, in seven bits. Written
// with 64-bit atomics where VISIBILITY_WRITE is defined, read as pairs of
// words, low word first, where VISIBILITY_READ is.
const uint PLAIN_TRIANGLE = 0x80000000u;
#ifdef VISIBILITY_WRITE
layout(std430, set = 2, binding = 15) buffer Visibility {
  uint64_t vis[];
};
#endif
#ifdef VISIBILITY_READ
layout(std430, set = 2, binding = 15) readonly buffer Visibility {
  uvec2 vis[];
};
#endif

// Where phase `phase`'s list of clusters for the compute rasterizer starts
// in `picked`, past every phase's picked and left-over clusters.
uint software_list(uint phase, uint max_picked) {
  return (2u * PHASE_COUNT + phase) * max_picked;
}

// How many triangles cluster `c` has, and how many vertices of its own.
uint triangle_count(VCluster c) {
  return c.meta.y & 0xFFu;
}

uint cluster_vertex_count(VCluster c) {
  return (c.meta.y >> 8u) & 0xFFu;
}

// Where cluster `c`'s words start in the pool's corners, which must be
// loaded: its own vertices as its page numbers them, then a word a
// triangle holding three numbers into those, a byte each.
uint cluster_words(VCluster c) {
  return pages[c.meta.z].x + c.meta.x;
}

// The page's number of cluster `c`'s own vertex `v`.
uint cluster_page_vertex(VCluster c, uint v) {
  return corners[cluster_words(c) + v];
}

// The cluster's own numbers of triangle `t`'s three corners.
uvec3 cluster_triangle(VCluster c, uint t) {
  uint packed = corners[cluster_words(c) + cluster_vertex_count(c) + t];
  return uvec3(packed & 0xFFu, (packed >> 8u) & 0xFFu, (packed >> 16u) & 0xFFu);
}

// The page's number of the vertex at corner `k` of cluster `c`.
uint corner_page_vertex(VCluster c, uint k) {
  uint packed = corners[cluster_words(c) + cluster_vertex_count(c) + k / 3u];
  return cluster_page_vertex(c, (packed >> (8u * (k % 3u))) & 0xFFu);
}

// The pool vertex at corner `k` of cluster `c`, which must be loaded.
uint corner_vertex(VCluster c, uint k) {
  return pages[c.meta.z].y + corner_page_vertex(c, k);
}
