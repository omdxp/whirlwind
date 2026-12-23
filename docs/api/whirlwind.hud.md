<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.hud

The panel in a scene's top-left corner: a title line, then smaller lines
under it, on a dark backing sized to fit them.

## hud_hide

```fun
pub fun hud_hide()
```

Leaves the panel out from now on.

## hud

```fun
pub fun hud(Gfx g, str title, str[] lines, num count)
```

Draws `title` and the first `count` of `lines` in the top-left corner.
