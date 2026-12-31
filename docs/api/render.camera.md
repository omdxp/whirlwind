<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.camera

A 2D camera: what part of the world shows on screen, how zoomed, and
smoothly following a target.

## Cam2D

```fun
pub compound Cam2D {
  Vector2 center;
  f32     zoom;
  f32     screen_w;
  f32     screen_h;
}
```

A camera centered on `center` in world space.

### Cam2D.follow

```fun
pub follow(Vector2 target, f32 rate, f32 dt)
```

Moves `rate` of the way toward `target` per second, frame rate aside.

### Cam2D.zoom_by

```fun
pub zoom_by(f32 factor, f32 lo, f32 hi)
```

Zooms by `factor`, kept between `lo` and `hi`.

### Cam2D.screen_to_world

```fun
pub screen_to_world(Vector2 p) Vector2
```

The world point under screen point `p`.

### Cam2D.world_to_screen

```fun
pub world_to_screen(Vector2 p) Vector2
```

Where world point `p` lands on screen.

### Cam2D.view

```fun
pub view() Rectangle
```

The part of the world on screen.

### Cam2D.sees

```fun
pub sees(Vector2 p, f32 radius) flag
```

True when a circle at `p` with `radius` is at least partly on screen.

## cam2d

```fun
pub fun cam2d(f32 screen_w, f32 screen_h) Cam2D
```

A camera for a `screen_w` by `screen_h` view, looking at the origin.
