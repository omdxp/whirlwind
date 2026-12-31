<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.settings

A game's settings: what a player may choose, each said once with what
it's called, what it does and what it is to begin with, so one menu
shows them all and one file keeps them. The engine's own are added by
`options`; a game adds its own beside them.

## SettingKind

```fun
pub enum SettingKind {
  Choice,
  Switch,
  Slider,
}
```

## Setting

```fun
pub compound Setting {
  // What it's saved as, the page of the menu it's on, what it's called
  // there and what it does.
  str         id;
  str         page;
  str         label;
  str         help;
  SettingKind kind;
  // A choice's names, its value being which, and how many of the last only
  // say how things are, there being no choosing them.
  Vec<str>    choices;
  num         only_said;
  // A slider's ends, how far one press moves it, and what's written after
  // its number, which is shown times `shown_as`.
  f32         least;
  f32         most;
  f32         step;
  f32         shown_as;
  str         unit;
  f32         value;
  f32         usual;
  // Whether the player chose it, rather than it being so to begin with.
  flag        chosen;
}
```

## Settings

```fun
pub compound Settings {
  Vec<Setting>   all;
  Vec<SavedText> texts;
  // Where they're kept.
  str            path;
  // Goes up by one each time any changes, for whoever goes by them to see
  // that one has.
  num            changes;
  num            saved;
}
```

### Settings.choice

```fun
pub choice(str page, str id, str label, str help, str* names, num count, num usual)
```

One of `count` `names`, `usual` of them to begin with.

### Settings.switch_on

```fun
pub switch_on(str page, str id, str label, str help, flag usual)
```

Something on or off.

### Settings.slider

```fun
pub slider(
  str page,
  str id,
  str label,
  str help,
  f32 least,
  f32 most,
  f32 step,
  f32 usual,
  f32 shown_as,
  str unit
)
```

A number from `least` to `most` in steps of `step`, shown times
`shown_as` with `unit` after it.

### Settings.only_say

```fun
pub only_say(str id, num count)
```

Has the last `count` of choice `id`'s names only say how things are.

### Settings.was_chosen

```fun
pub was_chosen(str id) flag
```

Whether the player chose what `id` is, now or before.

### Settings.place

```fun
pub place(str id) num
```

Which setting is `id`, or -1.

### Settings.number

```fun
pub number(str id) f32
```

Its value: which choice, 1 for on, or a slider's number; 0 for one
there isn't.

### Settings.on

```fun
pub on(str id) flag
```

### Settings.picked

```fun
pub picked(str id) num
```

### Settings.put_at

```fun
pub put_at(num i, f32 value)
```

Sets setting `i`, held to what it may be.

### Settings.put

```fun
pub put(str id, f32 value)
```

### Settings.put_all

```fun
pub put_all(str list)
```

Puts every setting `list` names, as `shadows=2,bloom=0`.

### Settings.move_by

```fun
pub move_by(num i, num by)
```

Moves setting `i` on by `by` steps: a choice or a switch round to its
first after its last, a slider to its end.

### Settings.steps

```fun
pub steps(num i) num
```

How many values setting `i` can be moved to, 0 for a slider.

### Settings.written

```fun
pub written(num i) str
```

What setting `i` is, as it's written beside it; the caller's to free.

### Settings.as_usual

```fun
pub as_usual(str page)
```

Everything on `page` as it was to begin with.

### Settings.begin_at

```fun
pub begin_at(str id, f32 value)
```

Has setting `id` be `value` till the player says otherwise, and once
it's put back.

### Settings.text

```fun
pub text(str id) str
```

Text saved as `id`, or "".

### Settings.put_text

```fun
pub put_text(str id, str text)
```

### Settings.load

```fun
pub load()
```

Reads what's kept, if anything is; what isn't known any more, or isn't
one of what it may be, is left as it was.

### Settings.save

```fun
pub save() str
```

Keeps them, if any changed since they were last. Why it couldn't, or
"".

### Settings.free

```fun
pub free()
```

## settings_new

```fun
pub fun settings_new(str path) Settings
```
