<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.gizmo

What a tool needs to work on a 3D world through a 2D screen: a view
that takes world points to the screen and the mouse back into the
world as a ray, rays tested against boxes and spheres, lines drawn over
the frame, and a gizmo that moves, turns and sizes a thing by handles
dragged with the mouse.

## View

```fun
pub compound View {
  Mat4 view;
  Mat4 view_proj;
  Mat4 inverse;
  Vec3 eye;
  f32  near;
  f32  width;
  f32  height;
}
```

A camera as a tool sees it: where it is, how it projects, and the
screen it fills, in screen units.

### View.to_screen

```fun
pub to_screen(Vec3 p, f32* x, f32* y) flag
```

Where `p` lands on the screen; false when it's behind the camera.

### View.ray

```fun
pub ray(f32 x, f32 y, Vec3* origin, Vec3* dir)
```

The ray from the camera through screen point `x, y`.

### View.segment

```fun
pub segment(Vec3 a, Vec3 b, f32* ax, f32* ay, f32* bx, f32* by) flag
```

The part of segment `a`-`b` in front of the camera, on the screen;
false when none of it is.

### View.units_at

```fun
pub units_at(Vec3 p) f32
```

How many world units a screen unit covers at `p`, for handles that
keep their size on screen: a metre along the camera's right, measured
on the screen.

## view_new

```fun
pub fun view_new(Vec3 eye, Vec3 target, f32 fov, f32 width, f32 height, f32 near, f32 far) View
```

A view from `eye` toward `target`, `fov` radians tall, onto a `width`
by `height` screen.

## ray_box

```fun
pub fun ray_box(Vec3 o, Vec3 d, Vec3 at, Quat turn, Vec3 size) f32
```

How far along the ray from `o` in direction `d` it first meets the box
centred on `at`, turned by `turn` and `size` across; -1 when it misses.

## ray_sphere

```fun
pub fun ray_sphere(Vec3 o, Vec3 d, Vec3 at, f32 radius) f32
```

How far along the ray it first meets the sphere at `at`; -1 when it
misses.

## closest_on_axis

```fun
pub fun closest_on_axis(Vec3 p, Vec3 axis, Vec3 o, Vec3 d, f32* s) flag
```

Where on the line through `p` along unit `axis` the ray from `o` along
unit `d` passes closest, as a distance along the axis; false when the
two run parallel.

## ray_ground

```fun
pub fun ray_ground(Vec3 o, Vec3 d, f32 y, Vec3* hit) flag
```

Where the ray meets the flat plane at height `y`; false when it runs
along it or away from it.

## component

```fun
pub fun component(Vec3 v, num i) f32
```

The `i`th of x, y and z.

## with_component

```fun
pub fun with_component(Vec3 v, num i, f32 value) Vec3
```

`v` with its `i`th component `value`.

## snapped

```fun
pub fun snapped(f32 v, f32 step) f32
```

`v` to the nearest multiple of `step`.

## segment_distance

```fun
pub fun segment_distance(f32 x, f32 y, f32 ax, f32 ay, f32 bx, f32 by) f32
```

How far point `x, y` lies from the segment `ax, ay`-`bx, by`.

## Lines

```fun
pub compound Lines {
  Gfx   g;
  Tex2D white;
}
```

Lines drawn over the frame, as thin quads of a one-pixel white texture.

### Lines.screen

```fun
pub screen(f32 ax, f32 ay, f32 bx, f32 by, f32 width, Color c)
```

A line from `ax, ay` to `bx, by`, `width` wide.

### Lines.world

```fun
pub world(View* v, Vec3 a, Vec3 b, f32 width, Color c)
```

The part of world segment `a`-`b` in front of the camera.

### Lines.box

```fun
pub box(View* v, Vec3 at, Quat turn, Vec3 size, f32 width, Color c)
```

The twelve edges of the box centred on `at`, turned by `turn`.

### Lines.ring

```fun
pub ring(View* v, Vec3 at, Vec3 axis, f32 radius, f32 width, Color c)
```

A circle about `axis` through `at`, `radius` across.

### Lines.grid

```fun
pub grid(View* v, Vec3 middle, f32 y, f32 extent, f32 spacing)
```

Lines every `spacing` across the ground at height `y`, `extent` out
from `middle` each way, fading toward the edge.

## lines_new

```fun
pub fun lines_new(Gfx g) Lines
```

## GizmoMode

```fun
pub enum GizmoMode {
  Move,
  Turn,
  Scale,
}
```

What a gizmo does to what it holds.

## Held

```fun
pub compound Held {
  Vec3 at;
  Vec3 size;
  Vec3 turn;
  flag turns;
  flag sizes;
}
```

What a gizmo works on: where it is, its size, and its turn in degrees
about x, y and z, applied x first, as `SceneBox.rotation` does; and
whether it can be turned and sized at all.

## Gizmo

```fun
pub compound Gizmo {
  GizmoMode mode;
  num       hot;
  num       held;
  // Set the frame a handle is grabbed, for the tool to remember what came
  // before for undo.
  flag      grabbed;
  Held      start;
  f32       start_s;
  f32       start_angle;
  f32       angle;
  Vec3      start_hit;
  f32       press_x;
  // Snapping: metres for moving and sizing, degrees for turning.
  f32       step;
  f32       angle_step;
}
```

Handles: 0 for none, 1 to 3 for the x, y and z axes or rings, 4 for the
middle, which moves along the ground or sizes all three axes at once.

### Gizmo.axis

```fun
pub axis(Held* h, num i) Vec3
```

The direction handle `i` (0 to 2) works along: world axes for moving,
the thing's own for sizing, and for turning the axis each angle turns
about, z in the world, y after z, and x after both.

### Gizmo.reach

```fun
pub reach(View* v, Held* h) f32
```

How long the handles reach, in world units, so they keep their size
on screen.

### Gizmo.handle_at

```fun
pub handle_at(View* v, Held* h, f32 mx, f32 my) num
```

The handle under the mouse at `mx, my`, or 0.

### Gizmo.update

```fun
pub update(View* v, Held* h, f32 mx, f32 my, flag pressed, flag down, flag snap) flag
```

Follows the mouse: `pressed` grabs the handle under it, holding drags
it, and letting go drops it. `snap` snaps to the steps. True when `h`
changed.

### Gizmo.draw

```fun
pub draw(Lines* l, View* v, Held* h)
```

Draws the handles, the one under the mouse or held brighter.

## gizmo_new

```fun
pub fun gizmo_new() Gizmo
```

## turn_rotation

```fun
pub fun turn_rotation(Vec3 turn) Quat
```

The rotation `turn` degrees make, x first, then y, then z.
