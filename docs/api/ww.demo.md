<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.demo

The `ww demo` scene: balls bouncing off the window's edges, and a
paddle the arrow keys or a stick move. Space adds a ball, R resets.

## run_demo

```fun
pub fun run_demo(num frames, str screenshot, str gpu) num
```

Opens the demo window; `frames` above zero stops it after that many
frames, and a non-empty `screenshot` saves the last one there. Returns
how many ran, or `NO_WINDOW`.
