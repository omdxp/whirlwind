<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.pause

The menu a game shows when it's paused, by Escape or a gamepad's Options
or Menu button: going on, the options, the controls, whatever the game
adds, who's to thank, and quitting. It draws itself over the picture and works what it
changes; the game only stops while it's open.

## PauseAsk

```fun
pub enum PauseAsk {
  Nothing,
  // It was closed: go on.
  Resume,
  Quit,
  // One of the game's own, by its place among those added.
  Added(num),
}
```

What the player asked of the game from the menu.

## PauseMenu

```fun
pub compound PauseMenu {
  Options*       options;
  Input*         input;
  Menu           menu;
  MenuPilot      pilot;
  // Whether it's up, and how far, from 0 to 1.
  flag           open;
  f32            up;
  // How loud the world behind it's heard, 1 as it is without it.
  f32            world;
  // Whether something shook the gamepad this frame.
  flag           shaken;
  PausePage      page;
  num            tab;
  Vec<AddedItem> added;
  Vec<Credit>    credits;
  // The action a control's being chosen for, by its place among those
  // told, or -1; whether that's one on a gamepad; whether everything's
  // been let go since it was asked for; and the seconds left to.
  num            choosing;
  flag           on_a_pad;
  flag           ready;
  f32            left;
  // Seconds left to agree to how the window's shown, 0 with nothing to
  // agree to, and what it was before.
  f32            unsure;
  Showing        agreed;
  MemoryMeter    memory;
  // Whether the mouse was held when it came up.
  flag           held_mouse;
}
```

### PauseMenu.add

```fun
pub add(str label, str help)
```

Adds something of the game's own to do, over quitting.

### PauseMenu.credit

```fun
pub credit(str what, str who, str terms)
```

Thanks `who` for `what` on a page of credits, which there is once
anybody's thanked, `terms` along its foot while it's chosen.

### PauseMenu.show

```fun
pub show(Gfx g)
```

### PauseMenu.show_page

```fun
pub show_page(Gfx g, str name)
```

Opens on the page called `name`: "main", "bindings", "credits", or one
of the options' in small letters.

### PauseMenu.step

```fun
pub step(Gfx g, f32 dt) PauseAsk
```

Opens the menu when it's asked for, and when it's open shows it and
does what it's told: call it each frame, after everything's drawn.

### PauseMenu.wait

```fun
pub wait(Gfx g, f32 dt)
```

Instead of `step` while another page of the game's own is up, a map or
a shop: the world goes quiet as it does behind the menu, and what
closes that page isn't asked of the menu too.

### PauseMenu.free

```fun
pub free()
```

## pause_menu

```fun
pub fun pause_menu(Gfx g, Options* options, Input* input) PauseMenu
```
