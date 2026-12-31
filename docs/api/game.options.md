<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.options

The settings every game made with the engine has, and what each does:
how it's shown, how much the picture's given, how it sounds, and how
its controls feel. A game opens them once its window is, puts any of its
own beside them, and calls `apply` each frame.

## PAGES

```fun
pub const num        PAGES      = 5;
```

The menu's pages, in order.

## PAGE_NAMES

```fun
pub const str[PAGES] PAGE_NAMES = ["Display", "Graphics", "Camera", "Sound", "Controls"];
```

## Options

```fun
pub compound Options {
  Settings        settings;
  // The sizes offered, and their names.
  Vec<ScreenSize> sizes;
  Vec<str>        names;
  // How it's shown now, and the settings as they last were applied.
  Showing         shown;
  num             applied;
  // Seconds until a new way of showing it is, 0 for none.
  f32             shows_in;
  f32             scale;
  // The preset as it was last, to tell choosing one from choosing a
  // setting it covers.
  num             preset;
  // How much of the window `Automatic` upscaling draws, whether it's left
  // to find that as it goes, and whether the preset is the machine's own
  // still, to be lowered if it's too much for it.
  Governor        governor;
  flag            tunes;
  flag            unchosen;
  // Whether it has been, which it only is once.
  flag            lowered;
  // Pictures a second the screen shows, 0 when that isn't known.
  f32             refresh;
  // How textures were kept as they were uploaded, and the megabytes more, or
  // less, those chosen since will take once they are again.
  num             textures;
  f32             textures_add;
}
```

### Options.suit

```fun
pub suit(Gfx g)
```

Begins from what suits this machine, `g`'s screen and GPU: all of the
screen, as good a picture as the GPU should manage, and as much of it
drawn as keeps frames coming, which it goes on finding out. What the
player chose before still comes first; call it before `load`.

### Options.prepare

```fun
pub prepare(SceneRenderer* r)
```

Has what's uploaded to `r` from here on be as the settings say: call it
once they're loaded, before anything is.

### Options.load

```fun
pub load()
```

Reads back what the player chose before, once every setting's there.

### Options.quality

```fun
pub quality() Quality
```

How much the picture's given.

### Options.drawn_scale

```fun
pub drawn_scale(f32 rows) f32
```

How much of a window `rows` tall is drawn.

### Options.show_now

```fun
pub show_now(Gfx g)
```

Shows the window as the settings say, at once.

### Options.show_again

```fun
pub show_again(Showing was)
```

Goes back to showing the window as `was`.

### Options.apply

```fun
pub apply(Gfx g, SceneRenderer* r, Input* in)
```

Has everything as the settings say, changing only what they changed.

### Options.apply_sound

```fun
pub apply_sound(Audio* au, f32 world, f32 music)
```

Has `au` as loud as the settings say, times `world` and `music`, less
than 1 while the game's paused.

### Options.free

```fun
pub free()
```

## options_new

```fun
pub fun options_new(str game, Gfx g, f32 fov) Options
```

The options of the game called `game`, whose window `g` is, `fov`
degrees wide to begin with; what a player chose before is read back.
Add the game's own to `settings`, then call `load`.
