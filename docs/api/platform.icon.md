<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.icon

The icon a window shows on its title bar and the taskbar: the game's
own, a picture at `ICON_FILE` or wherever `set_icon` says, else
Whirlwind's emblem, which is built in. macOS shows an application's icon
and not a window's, so there it's left to the bundle it's in.

## ICON_FILE

```fun
pub const str    ICON_FILE  = "assets/icon.png";
```

Where a game's own icon is looked for, among the files it ships with: a
PNG, best square and 256 or more across.

## set_icon

```fun
pub fun set_icon(str path)
```

Has windows opened from now on show the PNG at `path`, among the files
the game ships with.

## icon_images

```fun
pub fun icon_images(str path) Vec<Image>
```

The icon at every size systems show it: the PNG at `path` made to fit,
or Whirlwind's own where there's none, or it can't be read, which is
said.

## free_icon_images

```fun
pub fun free_icon_images(Vec<Image>* images)
```

Frees what `icon_images` gave.

## icon_window

```fun
pub fun icon_window(raw* handle)
```

Gives the window `handle` its icon.
