<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.walk_rules

How `ww walk` plays, decided by its gameplay code (walkplay.fn). The
game and the gameplay library both read this layout, so a library built
from an older one is refused rather than read wrongly.

## WalkRules

```fun
pub compound WalkRules {
  // Meters a second, walking flat out.
  f32 walk_speed;
  // How fast it leaves the ground when it jumps.
  f32 jump_speed;
  // How quickly it reaches the speed it's asked for: higher is snappier.
  f32 grip;
  // Radians a second the arrows turn the camera.
  f32 turn_speed;
  // How far behind and above the walker the camera sits, in meters.
  f32 camera_distance;
  f32 camera_height;
}
```
