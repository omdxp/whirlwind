<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.quality

How much the picture is given: what a player's graphics settings turn
up and down, whatever scene is drawn. A scene asks for what it wants;
this is how much of it the machine is up to.

## Level

```fun
pub enum Level {
  Off    = 0,
  Low    = 1,
  Medium = 2,
  High   = 3,
}
```

## Quality

```fun
pub compound Quality {
  // How far the sun's shadows are looked for, or its maps reach: off for
  // none.
  Level shadows;
  // What surfaces reflect. Without rays: off, the sky and the light round
  // them alone, otherwise what's on screen too. With them: off, the sky and the
  // light round them alone; low, that and what's there in smooth ones;
  // medium, in all; high, lit in turn by a ray of its own.
  Level reflections;
  // The light close things throw on each other: off, only what the light
  // probes hold; and more rays for it the higher, or, without rays, more
  // probes brought up to date a frame.
  Level bounces;
  // How fine what's far off is drawn.
  Level detail;
  flag  bloom;
  flag  flares;
  flag  motion_blur;
  flag  depth_of_field;
  // Water on the lens, and the corners a lens darkens.
  flag  lens;
  // Shafts of light and shade through haze.
  flag  shafts;
  // How much brighter than it is all of it is shown, in stops.
  f32   brighter;
}
```

### Quality.for_shaders

```fun
pub for_shaders(f32* four)
```

What shaders read of it: how far shadows reach, the roughest surface
reflecting by rays, 1 for what those meet to be lit by a ray too, and
the level of light bouncing close by.

### Quality.mapped

```fun
pub mapped() f32
```

The share of a scene's reach its shadow maps cover.

### Quality.captured

```fun
pub captured() num
```

How many light probes are drawn a frame.

### Quality.coarser

```fun
pub coarser() f32
```

## quality_full

```fun
pub fun quality_full() Quality
```

Everything there is.
