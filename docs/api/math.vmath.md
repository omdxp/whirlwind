<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# math.vmath

3D and 4D math on `std.simd`: vectors, column-major matrices and
quaternions, each held in 128-bit registers so the arithmetic runs four
lanes at a time.

## Vec3

```fun
pub compound Vec3 {
  F32x4 v;
}
```

A 3D vector. The fourth lane stays zero.

### Vec3.x

```fun
pub x() f32
```

### Vec3.y

```fun
pub y() f32
```

### Vec3.z

```fun
pub z() f32
```

### Vec3.scale

```fun
pub scale(f32 s) Vec3
```

Every component times `s`.

### Vec3.dot

```fun
pub dot(Vec3 o) f32
```

### Vec3.cross

```fun
pub cross(Vec3 o) Vec3
```

### Vec3.length

```fun
pub length() f32
```

### Vec3.normalize

```fun
pub normalize() Vec3
```

A unit-length copy, or zero when the length is zero.

### Vec3.lerp

```fun
pub lerp(Vec3 o, f32 t) Vec3
```

The point `t` of the way from `self` to `o`.

### Vec3.point

```fun
pub point() Vec4
```

As a point, `w = 1`.

## Vec4

```fun
pub compound Vec4 {
  F32x4 v;
}
```

A 4D vector, or a point with `w = 1`.

### Vec4.x

```fun
pub x() f32
```

### Vec4.y

```fun
pub y() f32
```

### Vec4.z

```fun
pub z() f32
```

### Vec4.w

```fun
pub w() f32
```

### Vec4.scale

```fun
pub scale(f32 s) Vec4
```

### Vec4.dot

```fun
pub dot(Vec4 o) f32
```

### Vec4.xyz_over_w

```fun
pub xyz_over_w() Vec3
```

The `x, y, z` part divided by `w`.

## Quat

```fun
pub compound Quat {
  F32x4 v;
}
```

A rotation as a unit quaternion, `x, y, z` the axis part and `w` the
scalar part.

### Quat.dot

```fun
pub dot(Quat o) f32
```

### Quat.normalize

```fun
pub normalize() Quat
```

### Quat.conjugate

```fun
pub conjugate() Quat
```

The inverse rotation, for a unit quaternion.

### Quat.rotate

```fun
pub rotate(Vec3 p) Vec3
```

`p` rotated.

### Quat.slerp

```fun
pub slerp(Quat o, f32 t) Quat
```

The rotation `t` of the way from `self` to `o`, along the shorter arc.

### Quat.to_mat4

```fun
pub to_mat4() Mat4
```

The same rotation as a matrix.

## Mat4

```fun
pub compound Mat4 {
  F32x4 c0;
  F32x4 c1;
  F32x4 c2;
  F32x4 c3;
}
```

A 4x4 matrix stored as four columns, as OpenGL and Vulkan expect.

### Mat4.mul_col

```fun
pub mul_col(F32x4 v) F32x4
```

The matrix times one column vector: a sum of the columns weighted by
its lanes.

### Mat4.transform

```fun
pub transform(Vec4 v) Vec4
```

### Mat4.transform_point

```fun
pub transform_point(Vec3 p) Vec3
```

`p` as a point, divided back down by `w`.

### Mat4.transform_dir

```fun
pub transform_dir(Vec3 d) Vec3
```

`d` as a direction, so translation leaves it alone.

### Mat4.max_scale

```fun
pub max_scale() f32
```

The most it stretches anything along any axis, as a sphere's radius
grows when placed by it.

### Mat4.at

```fun
pub at(num row, num col) f32
```

The element at `row`, `col`.

### Mat4.transpose

```fun
pub transpose() Mat4
```

### Mat4.store

```fun
pub store(f32* out)
```

The inverse, or the identity when the matrix has none.
Writes the sixteen floats, column by column, to `out`.

### Mat4.inverse

```fun
pub inverse() Mat4
```

## Mat3

```fun
pub compound Mat3 {
  F32x4 c0;
  F32x4 c1;
  F32x4 c2;
}
```

A 3x3 matrix for 2D affine transforms, stored as three columns.

### Mat3.mul_col

```fun
pub mul_col(F32x4 v) F32x4
```

### Mat3.transform_point

```fun
pub transform_point(f32 x, f32 y) F32x4
```

The 2D point `x, y` transformed, as `x, y` in lanes 0 and 1.

## vec3

```fun
pub fun vec3(f32 x, f32 y, f32 z) Vec3
```

A 3D vector from its components.

## vec3_splat

```fun
pub fun vec3_splat(f32 s) Vec3
```

A 3D vector with every component set to `s`.

## vec4

```fun
pub fun vec4(f32 x, f32 y, f32 z, f32 w) Vec4
```

A 4D vector from its components.

## quat

```fun
pub fun quat(f32 x, f32 y, f32 z, f32 w) Quat
```

The rotation whose quaternion components are `x`, `y`, `z` and `w`,
as glTF writes them.

## quat_identity

```fun
pub fun quat_identity() Quat
```

The identity rotation.

## quat_axis_angle

```fun
pub fun quat_axis_angle(Vec3 axis, f32 radians) Quat
```

A rotation of `radians` around `axis`, which needs no normalizing first.

## quat_from_to

```fun
pub fun quat_from_to(Vec3 from, Vec3 to) Quat
```

The shortest rotation turning direction `from` onto direction `to`,
neither of which needs normalizing first.

## quat_from_axes

```fun
pub fun quat_from_axes(Vec3 x, Vec3 y, Vec3 z) Quat
```

The rotation turning the x, y and z axes onto `x`, `y` and `z`, which
must be at right angles and of length 1.

## mat4_load

```fun
pub fun mat4_load(f32* m) Mat4
```

The matrix whose sixteen floats, column by column, are at `m`.

## mat4_identity

```fun
pub fun mat4_identity() Mat4
```

## mat4_translation

```fun
pub fun mat4_translation(Vec3 t) Mat4
```

## mat4_scaling

```fun
pub fun mat4_scaling(Vec3 s) Mat4
```

## mat4_trs

```fun
pub fun mat4_trs(Vec3 t, Quat r, Vec3 s) Mat4
```

Translation, then rotation, then scale, applied to a point right to left:
scaled first, then rotated, then moved.

## mat4_perspective

```fun
pub fun mat4_perspective(f32 fov_y, f32 aspect, f32 near, f32 far) Mat4
```

A right-handed perspective projection with depth mapped to 0..1, as
Vulkan and Direct3D expect.

## mat4_ortho

```fun
pub fun mat4_ortho(f32 left, f32 right, f32 bottom, f32 top, f32 near, f32 far) Mat4
```

A right-handed orthographic projection with depth mapped to 0..1.

## mat4_look_at

```fun
pub fun mat4_look_at(Vec3 eye, Vec3 target, Vec3 up) Mat4
```

A right-handed view matrix looking from `eye` toward `target`.

## mat3_identity

```fun
pub fun mat3_identity() Mat3
```

## mat3_transform2d

```fun
pub fun mat3_transform2d(f32 tx, f32 ty, f32 radians, f32 sx, f32 sy) Mat3
```

A 2D transform that scales by `sx, sy`, rotates by `radians`, then moves
by `tx, ty`.

## smooth_step

```fun
pub fun smooth_step(f32 t) f32
```

From 0 to 1 as `t` goes, starting and ending slowly.
