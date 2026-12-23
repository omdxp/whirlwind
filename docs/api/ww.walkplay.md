<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.walkplay

The walk's gameplay. `ww walk` calls it directly, or with `-hot` loads
it from the `walkplay` library fun.toml builds, so editing this file and
running `fun build` changes how the running game plays.

## walk_rules_size

```fun
pub fun walk_rules_size() num
```

How big the game expects `WalkRules` to be, to refuse a stale library.

## walk_rules_fill

```fun
pub fun walk_rules_fill(WalkRules* rules)
```
