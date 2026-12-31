<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# math.frustum

What a camera or a shadow cascade sees: the six planes bounding the
space a view-projection matrix maps inside its clip volume, and whether
a sphere reaches inside them. Clip space is OpenGL's, with depth from
-1 to 1, as the matrices here are built.

## Frustum

```fun
pub compound Frustum {
  // Each plane as (a, b, c, d): a point p is inside when
  // a*p.x + b*p.y + c*p.z + d >= 0. The normal (a, b, c) has length 1.
  Vec4[6] planes;
}
```

### Frustum.sees_sphere

```fun
pub sees_sphere(Vec3 center, f32 radius) flag
```

Whether any of the sphere at `center` with `radius` is inside.

## frustum_of

```fun
pub fun frustum_of(Mat4 view_proj) Frustum
```

The frustum `view_proj` sees.

## SphereBox

```fun
pub compound SphereBox {
  Vec3 lo;
  Vec3 hi;
  flag any;
}
```

The box round a set of spheres, grown by one at a time, and the sphere
round that box: what holds a thing made of parts, each held by its own.

### SphereBox.hold

```fun
pub hold(Vec3 center, f32 radius)
```

Takes in the sphere at `center` of `radius`.

### SphereBox.center

```fun
pub center() Vec3
```

### SphereBox.radius

```fun
pub radius() f32
```

## sphere_box

```fun
pub fun sphere_box() SphereBox
```

A box with nothing held yet.
