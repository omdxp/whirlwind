// Point lights, and the clusters the view is cut into for them: tiles
// across the screen by slices of depth, each listing the lights that reach
// it. A compute pass fills the lists each frame; shading reads them.
const uint CLUSTERS_X = 16u;
const uint CLUSTERS_Y = 9u;
const uint CLUSTERS_Z = 24u;
const uint CLUSTER_COUNT = CLUSTERS_X * CLUSTERS_Y * CLUSTERS_Z;
// Lights a cluster lists at most.
const uint CLUSTER_LIGHTS = 64u;

// Position and range, then color times intensity.
struct PointLight {
  vec4 pos_range;
  vec4 color;
};

layout(std430, set = 0, binding = 3) readonly buffer Lights {
  PointLight lights[];
};

#ifdef CLUSTER_WRITER
layout(std430, set = 0, binding = 4) writeonly buffer ClusterCounts {
  uint cluster_counts[];
};
layout(std430, set = 0, binding = 5) writeonly buffer ClusterLights {
  uint cluster_lights[];
};
#else
layout(std430, set = 0, binding = 4) readonly buffer ClusterCounts {
  uint cluster_counts[];
};
layout(std430, set = 0, binding = 5) readonly buffer ClusterLights {
  uint cluster_lights[];
};
#endif

// The depth slice a point `depth` along the camera's view falls in:
// slices grow with distance, evenly in its logarithm.
uint cluster_slice(float depth) {
  float near = frame.screen.z;
  float far = frame.screen.w;
  float t = log(max(depth, near) / near) / log(far / near);
  return min(uint(t * float(CLUSTERS_Z)), CLUSTERS_Z - 1u);
}
