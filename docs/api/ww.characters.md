<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.characters

The `ww characters` scene: a scanned head lit as skin, short hair grown
over its scalp, a pair of eyes beside it and a swatch of cloth, on a
plinth in the sun, the camera close. Needs `scripts/fetch-assets.sh`
run first.

## CharactersOptions

```fun
pub compound CharactersOptions {
  num frames;
  str shot;
  flag uncapped;
  flag profile;
  f32 hour;
  flag reference;
  num strands;
  f32 moment;
}
```

How the scene runs: for `frames` frames, or until the window closes
when 0; `shot` saves the last frame; `uncapped` turns vsync off;
`profile` prints each render pass's time on the GPU; the sun where it
stands at `hour` on midsummer's day; `reference` path traces it;
`strands` hairs grow on the head; and the face plays its performance,
or holds it `moment` seconds in when that isn't below zero.

## characters_options

```fun
pub fun characters_options() CharactersOptions
```

## CharactersStats

```fun
pub compound CharactersStats {
  num frames;
  f64 seconds;
  str error;
}
```

What `run_characters` reports back: frames drawn, or `NO_WINDOW` or
`NO_FEATURE` and why.

## run_characters

```fun
pub fun run_characters(CharactersOptions o) CharactersStats
```

Runs the scene as `o` says.
