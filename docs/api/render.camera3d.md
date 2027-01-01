<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.camera3d

A 3D camera that flies: a position and which way it faces, as yaw
around the vertical and pitch up or down, moved by keys each frame.
Pitch stops short of straight up and down, where yaw would lose its
meaning.

## Cam3D

```fun
pub compound Cam3D {
  Vec3 position;
  // Radians: yaw 0 faces -z, growing toward +x; pitch 0 faces level.
  f32  yaw;
  f32  pitch;
  // How far it leans to its right about where it looks, as into a turn.
  f32  roll;
  // Units a second, and radians a second turning.
  f32  speed;
  f32  turn_speed;
}
```

### Cam3D.forward

```fun
pub forward() Vec3
```

The way it faces, of length 1.

### Cam3D.right

```fun
pub right() Vec3
```

Its right, level with the ground.

### Cam3D.update

```fun
pub update(Cam3DInput input, f32 dt)
```

Turns and moves it `dt` seconds by `input`: forward along where it
looks, sideways and up level with the ground.

### Cam3D.view

```fun
pub view() Mat4
```

The view matrix it sees through.

## cam3d

```fun
pub fun cam3d(Vec3 position, f32 yaw, f32 pitch) Cam3D
```

A camera at `position` facing `yaw` and `pitch`.

## near_within

```fun
pub fun near_within(f32 clear, f32 fov, f32 aspect) f32
```

How far out the near plane may be, seen `fov` radians up and down and
`aspect` times that across, for nothing as far as `clear` from the camera
to be cut open: its corners are further off than its middle.

## Cam3DInput

```fun
pub compound Cam3DInput {
  f32 forward;
  f32 right;
  f32 up;
  f32 turn_right;
  f32 turn_up;
  // Moves this many times faster.
  f32 boost;
}
```

What a frame's held keys ask of the camera, each -1 to 1.
