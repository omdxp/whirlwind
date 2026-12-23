# Animation

## Skeletal animation

A skinned glTF model loads with its skeleton and its clips. `animation`
samples a clip into a pose, a translation, rotation and scale a joint,
blends poses, and turns a pose into one matrix a joint, which
`Scene3D.draw_skinned` draws the model with; the vertices are bent on the
GPU in a compute pass.

An `Animator` plays a model's clips by states:

```fun
Animator a = animator_new(&model);
num idle = a.add_state("idle", "Survey", 1, true);
// Walking blends into running as speed goes from 1.5 to 4.5.
Vec<str> clips;
clips.init(2);
clips.push("Walk");
clips.push("Run");
Vec<f32> at;
at.init(2);
at.push(1.5);
at.push(4.5);
num moving = a.add_blend("moving", "speed", &clips, &at);
a.add_transition(idle, moving, "speed", false, 0.2, 0.25);
a.add_transition(moving, idle, "speed", true, 0.2, 0.25);

a.set("speed", speed);
a.update(dt);
a.skin(&joints[0]);
```

A state plays one clip, or blends several by a parameter, as walking
blends into running by speed; a transition crossfades from one state to
another when a parameter crosses a value. A scene's `[player]` sets this
up from `idle`, `gaits` and `gait_speeds`.

## Motion matching

With `motion = "assets/mocap/100style"` in a scene's `[player]`, the
player is moved by motion matching rather than by clips:

- Every frame of the motion capture in that folder, BVH files read by
  `bvh`, is described by where the feet are and how they move, how the
  hips move, and where the path ahead goes, 27 numbers a frame
  (`motion_database`).
- Ten times a second, the frame best matching the player's pose and the
  way they're steered takes over (`motion_matcher`), the jump from the
  last pose faded out rather than crossfaded, so feet don't slide.
- The player is drawn as a plain body built over the capture's skeleton
  (`mannequin`).

`scripts/fetch-assets.sh` fetches the neutral style of Ian Mason's
100STYLE dataset, CC BY 4.0. The city scene's player moves this way.

## Faces

A glTF mesh's morph targets load as shapes, with their names, and clips
can animate their weights. `Scene3D.draw_skinned` blends a shaped model
toward its shapes by the weights it's given, on the GPU in the same pass
that bends skinned meshes. `ww characters` plays a scanned face's
captured performance through its 52 expression shapes (Filmic Worlds,
CC0).
