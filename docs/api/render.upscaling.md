<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.upscaling

What builds the whole picture up from a world drawn smaller, over the
frames before it. The engine's own way runs anywhere; the rest are
libraries of their makers', each for the machines it's made for.

## Upscaling

```fun
pub enum Upscaling {
  // The engine's own anti-aliasing.
  Own = 0,
  // AMD FidelityFX Super Resolution 3.1, on any GPU under Windows.
  Fsr = 1,
}
```

## UPSCALINGS

```fun
pub const num             UPSCALINGS = 2;
```

## UPSCALING_NAMES

```fun
pub const str[UPSCALINGS] UPSCALING_NAMES = ["Whirlwind", "AMD FSR 3.1"];
```
