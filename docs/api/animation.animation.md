<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# animation.animation

Skeletal animation: a model's clips sampled into poses, poses blended,
and an animator that moves between states as the game's parameters
change, crossfading as it goes. A pose ends as one matrix a joint, what
a renderer bends a skinned mesh with. Nothing here knows which renderer
draws it.

## Pose

```fun
pub compound Pose {
  Vec<JointPose> joints;
}
```

Every joint's own pose, relative to its parent.

### Pose.free

```fun
pub free()
```

## pose_rest

```fun
pub fun pose_rest(Skeleton* s) Pose
```

A skeleton's rest pose.

## clip_sample

```fun
pub fun clip_sample(AnimClip* clip, Skeleton* s, f32 time, Pose* out)
```

Writes `clip` at `time` seconds into `out`, over the rest pose for joints
it doesn't move. `out` must hold one pose per joint.

## clip_weights

```fun
pub fun clip_weights(AnimClip* clip, f32 time, f32* out, num count)
```

How far `clip` at `time` seconds blends the model's shaped meshes toward
each of their `count` shapes, into `out`; none for shapes it doesn't
move.

## pose_blend

```fun
pub fun pose_blend(Pose* a, Pose* b, f32 w, Pose* out)
```

`a` toward `b` by `w`, 0 for all `a` and 1 for all `b`, into `out`,
which may be either of them.

## joint_world

```fun
pub fun joint_world(Skeleton* s, Pose* pose, num j) Mat4
```

Joint `j`'s place in the model for `pose`, its chain up to the root
composed alone: the same as `pose_world` gives it, for a caller wanting
a joint or two rather than every one.

## pose_world

```fun
pub fun pose_world(Skeleton* s, Pose* pose, Mat4* out)
```

Each joint's place in the model for `pose`, into `out`, one a joint,
worked out parents first.

## pose_skin

```fun
pub fun pose_skin(Skeleton* s, Pose* pose, Mat4* out)
```

The matrix bending each joint's vertices for `pose`, into `out`, one a
joint: from the mesh as bound to where the joint has moved it.

## AnimState

```fun
pub compound AnimState {
  str      name;
  Vec<num> clips;
  Vec<f32> at;
  // The parameter blending them; "" for a single clip.
  str      param;
  f32      speed;
  flag     loops;
}
```

A state the animator can be in: one clip, or clips blended by a
parameter, each placed at the parameter's value where it plays alone.

## AnimTransition

```fun
pub compound AnimTransition {
  num  from;
  num  to;
  str  param;
  flag below;
  f32  value;
  f32  fade;
}
```

Moves from state `from` (-1 for any) to `to` when parameter `param` is
above `value`, or below it when `below`, fading over `fade` seconds.

## Animator

```fun
pub compound Animator {
  Model*              model;
  Vec<AnimState>      states;
  Vec<AnimTransition> transitions;
  Map<str, f32>       params;
  num                 current;
  num                 previous;
  // How far through a cycle each state is, from 0 to 1: blended clips
  // share it, so a walk and a run stay in step.
  f32                 phase;
  f32                 previous_phase;
  // Seconds into the crossfade from `previous`, and how long it lasts.
  f32                 fading;
  f32                 fade_length;
  Pose                a;
  Pose                b;
  Pose                pose;
}
```

### Animator.add_state

```fun
pub add_state(str name, str clip, f32 speed, flag loops) num
```

Adds a state playing clip `clip` (by name) and returns it; the first
state added is where the animator starts.

### Animator.add_blend

```fun
pub add_blend(str name, str param, Vec<str>* clips, Vec<f32>* at) num
```

Adds a state blending `clips` by parameter `param`, clip `i` alone
where the parameter is `at[i]` (rising), and returns it.

### Animator.add_transition

```fun
pub add_transition(num from, num to, str param, flag below, f32 value, f32 fade)
```

### Animator.set

```fun
pub set(str param, f32 value)
```

### Animator.get

```fun
pub get(str param) f32
```

### Animator.state_name

```fun
pub state_name() str
```

The state it's in, by name.

### Animator.play

```fun
pub play(num to, f32 fade)
```

Fades to state `to` over `fade` seconds, starting it from its start.

### Animator.update

```fun
pub update(f32 dt)
```

Moves `dt` seconds on: takes the first transition whose condition
holds, advances the states playing, and works out the pose.

### Animator.skin

```fun
pub skin(Mat4* out)
```

The skinning matrices for the pose now, one a joint, into `out`.

### Animator.free

```fun
pub free()
```

## animator_new

```fun
pub fun animator_new(Model* model) Animator
```

An animator for `model`, with no states yet.
