// Light probes are kept at two levels: near ones a spacing apart, and far
// ones, as many again, this many times further apart, for what's past the
// near ones' box. Both are in the same volume textures, the far ones behind
// the near along z, each level with a slice more at either end holding what
// wraps round to there, for filtering to blend across.
const int PROBE_LEVELS = 2;
const float FAR_APART = 4.0;

// How far apart the probes of `level` are, those of the near one `spacing`.
float level_spacing(int level, float spacing) {
  return level == 0 ? spacing : spacing * FAR_APART;
}

// Which level the probe kept in `slot` is of, in a grid of `dims` a level.
int level_of(int slot, ivec3 dims) {
  return slot / (dims.x * dims.y * dims.z);
}
