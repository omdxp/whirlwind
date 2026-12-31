<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.shadow

Cascaded shadow maps for a directional light: the camera's view is cut
into slices by distance, nearer slices thinner, and each slice gets its
own shadow map seen from the light, fitted around a sphere holding the
slice so it keeps its size as the camera turns, and moved only in whole
shadow map texels so shadow edges don't crawl as the camera moves.

With anchors, a cascade covers its slice with room to spare and stays
where it is until the slice leaves that room, so its view doesn't
change at all while the camera moves a little: what's drawn into it can
be kept from one frame to the next.

## CASCADES

```fun
pub const num CASCADES = 3;
```

## Cascades

```fun
pub compound Cascades {
  // What each cascade's shadow map sees, from the light.
  Mat4[3] view_proj;
  // Where each cascade ends, as a distance along the camera's view.
  f32[3]  ends;
}
```

## CASCADE_ROOM

```fun
pub const f32 CASCADE_ROOM = 1.25;
```

How much wider than its slice an anchored cascade is.

## CascadeAnchors

```fun
pub compound CascadeAnchors {
  Vec3[3] center;
  f32[3]  radius;
  flag[3] placed;
  Vec3    light;
}
```

Where each cascade stays put: the sphere it covers, and the light it
was placed for.

## cascade_anchors

```fun
pub fun cascade_anchors() CascadeAnchors
```

## cascade_end

```fun
pub fun cascade_end(f32 near, f32 far, num i, num count) f32
```

Where slice `i` of `count` between `near` and `far` ends: halfway between
even and logarithmic spacing, which keeps near slices sharp without
starving far ones.

## cascades_fit

```fun
pub fun cascades_fit(
  Mat4            view,
  f32             fov,
  f32             aspect,
  f32             near,
  f32             far,
  Vec3            light_dir,
  num             resolution,
  CascadeAnchors* anchors
) Cascades
```

Fits the cascades for a camera with `view`, vertical field of view
`fov`, `aspect`, seeing from `near` to `far`, lit along `light_dir`,
with shadow maps `resolution` texels across. With `anchors`, each
cascade stays where it was while its slice still fits in it.
