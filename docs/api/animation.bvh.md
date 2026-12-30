<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# animation.bvh

Motion capture read from BVH files: a hierarchy of named joints, each
an offset from its parent with the rotations, and for the root the
position, it's moved by; then frames, one per line, of those values in
that order. A capture becomes a skeleton and a clip the animation code
plays, joints at rest where the offsets put them. The ends a joint
chain closes with become joints too, moved by nothing, so a body built
over the skeleton reaches the hands, feet and head.

## Capture

```fun
pub compound Capture {
  Skeleton skeleton;
  Vec<str> names;
  AnimClip clip;
  f32      frame_time;
  num      frames;
}
```

A capture: its skeleton and the names of its joints in order, and its
frames as one clip, `frame_time` seconds apart.

### Capture.joint

```fun
pub joint(str name) num
```

Which joint is named `name`, or -1.

### Capture.free

```fun
pub free()
```

## bvh_parse

```fun
pub fun bvh_parse(str text, f32 scale) Result<Capture, str>
```

Reads a capture from BVH `text`, its lengths multiplied by `scale` (0.01
for one in centimetres); why it couldn't, as an error.

## bvh_load

```fun
pub fun bvh_load(str path, f32 scale) Result<Capture, str>
```

Reads the capture in the BVH file at `path`, as `bvh_parse` does.
