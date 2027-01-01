<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.alert

A box over everything else with something the player has to know when
there's no window of the game's to say it in, as why it couldn't start.

## alert

```fun
pub fun alert(str title, str text) flag
```

Shows `text` in a box titled `title` until it's dismissed; false where
the system has nowhere to show one, and for a program started from a
terminal, which has said it there: the box would wait behind its window.
