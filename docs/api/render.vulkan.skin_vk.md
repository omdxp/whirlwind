<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.skin_vk

Skinned meshes bent on the GPU: a compute pass blends each one's
vertices toward the shapes it's given weights for, then moves them by
its joints into a buffer of the frame's own, in the layout rigid meshes
have, so the shadow and world passes draw them like any other mesh.

Every skinned mesh's rest vertices and influences sit in two shared
buffers, a range each, and a shaped mesh's offsets in a third; ranges
freed by an unloaded mesh are used again.

## MAX_SKIN_VERTICES

```fun
pub const num MAX_SKIN_VERTICES = 8388608;
```

## MAX_BENT_VERTICES

```fun
pub const num MAX_BENT_VERTICES = 2097152;
```

Vertices a frame may bend, across every skinned draw: a crowd bends the
same few meshes over and over.

## MAX_SKIN_JOINTS

```fun
pub const num MAX_SKIN_JOINTS   = 32768;
```

Joint matrices a frame may use, across every skinned draw.

## MAX_SHAPE_OFFSETS

```fun
pub const num MAX_SHAPE_OFFSETS = 1048576;
```

Shape offsets the shared buffer holds, a vertex's for one shape each,
across every shaped mesh; and the shape weights a frame may use.

## MAX_SHAPE_WEIGHTS

```fun
pub const num MAX_SHAPE_WEIGHTS = 4096;
```

## GpuSkinning

```fun
pub compound GpuSkinning {
  VkContext*   ctx;
  GpuBuffer    source;
  GpuBuffer    influences;
  GpuBuffer    offsets;
  // Which vertices of the shared buffers meshes hold, and which shape
  // offsets.
  Ranges       slots;
  Ranges       offset_slots;
  // Each frame slot's joints, shape weights and bent vertices, and how
  // much of each this frame has used.
  GpuBuffer[2] joints;
  GpuBuffer[2] weights;
  GpuBuffer[2] bent;
  num          joints_used;
  num          weights_used;
  num          bent_used;
  // How many vertices this frame asked to bend, and how many times the
  // usual stray a lighter version may have so they all fit, at least 1.
  num          bent_wanted;
  f32          coarser;
  u64          layout;
  u64          pool;
  u64[2]       sets;
  // Which frame slots' sets still name buffers since outgrown.
  flag[2]      outgrown;
  GpuPipeline  pipe;
  Vec<SkinJob> jobs;
}
```

### GpuSkinning.add_shapes

```fun
pub add_shapes(MeshData* m) num
```

Places `m`'s shape offsets in the shared buffer, and returns where
they start, or -1 when it has none or there's no room.

### GpuSkinning.release_shapes

```fun
pub release_shapes(num first, num count)
```

Gives back a mesh's shape offsets once no frame bends it any more.

### GpuSkinning.add

```fun
pub add(MeshData* m) num
```

Places `m`'s rest vertices and influences in the shared buffers, and
returns where they start, or -1 when there's no room.

### GpuSkinning.release

```fun
pub release(num first, num count)
```

Gives back a mesh's run once no frame bends it any more.

### GpuSkinning.begin_frame

```fun
pub begin_frame()
```

### GpuSkinning.put_weights

```fun
pub put_weights(f32* weights, num count, num* used) num
```

Copies this frame's weights for `count` shapes, those that blend at
all, and returns where they start; how many there are goes in
`used`. Past the frame's room, none blend.

### GpuSkinning.put_joints

```fun
pub put_joints(Mat4* joints, num count) num
```

Copies `count` joint matrices for this frame and returns where they
start, or -1 when the frame has no room left.

### GpuSkinning.want

```fun
pub want(num count)
```

Counts `count` vertices towards what this frame would bend.

### GpuSkinning.fits

```fun
pub fits(num count) flag
```

Whether this frame has room left to bend `count` vertices more.

### GpuSkinning.bend

```fun
pub bend(
  num src_first,
  num count,
  num joint_base,
  num offset_first,
  num weight_first,
  num weight_count
) num
```

Bends `count` vertices from `src_first` this frame: toward their
shapes, offsets from `offset_first`, by the `weight_count` weights
from `weight_first`, then by the joints from `joint_base`. Returns
where in `bent_buffer()` they'll be, or -1 when the frame has no room
left.

### GpuSkinning.previous_bent_buffer

```fun
pub previous_bent_buffer() GpuBuffer
```

This frame's bent vertices.
The buffer the frame before this one wrote its bent vertices to, for
where skinned copies were then.

### GpuSkinning.bent_buffer

```fun
pub bent_buffer() GpuBuffer
```

### GpuSkinning.record

```fun
pub record()
```

Records this frame's bending into the compute pass being recorded.

### GpuSkinning.free

```fun
pub free()
```

## gpu_skinning_new

```fun
pub fun gpu_skinning_new(VkContext* c) Result<GpuSkinning*, str>
```
