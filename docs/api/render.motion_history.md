<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.motion_history

Tells each thing drawn where it was last frame, for its motion and for
how it's shaded.

## MotionEntry

```fun
pub compound MotionEntry {
  f32[16] model;
  num     bent;
  // Whether it has moved since it was first drawn.
  flag    roams;
}
```

Where one copy of a mesh was drawn in a frame: its model matrix and, for
a skinned one, where its bent vertices were in that frame's buffer, or
-1.

## MotionHistory

```fun
pub compound MotionHistory {
  num              frame;
  Vec<MotionEntry> last;
  Vec<MotionEntry> now;
  // Where in `last` the next copy noted is looked for first.
  num              next;
  // Whether any copy has ever moved.
  flag             travels;
}
```

A mesh's copies as drawn last frame and so far this frame, in the order
they were drawn: a copy is taken to be the one drawn in the same place
in that order last frame. Scenes draw their objects in a steady order,
so it holds; where copies between were left out or added, as trees are
coming into view and going out of it, one that stands still is found
again by standing exactly where it did. A mesh with copies that go about
has every one noted, drawn or not, so none is taken for another.

### MotionHistory.note

```fun
pub note(num frame, f32* model, num bent) MotionEntry
```

Notes a copy in frame `frame` with `model` and, if skinned, its bent
vertices at `bent`; returns where it was last frame, itself when it
wasn't there, and whether it goes about.

## motion_history_new

```fun
pub fun motion_history_new() MotionHistory*
```

## motion_history_free

```fun
pub fun motion_history_free(MotionHistory* h)
```
