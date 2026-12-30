<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# edit.editor

The scene editor: a scene file opened in a window, its boxes, where the
player starts and the stops of its tour picked with the mouse and moved,
turned and sized by a gizmo or typed into an inspector; boxes added,
copied and deleted; the player's look chosen from the models under
`assets/`; a city's lots made buildings, parks or empty and its
buildings raised or rebuilt; every change undoable; the file saved, and
the game played from it. A game running from the same file rebuilds its level each time
it's saved, so the two can sit side by side.

## PickKind

```fun
pub enum PickKind {
  None,
  Spawn,
  Box,
  Prop,
  Stop,
  Marker,
  Lot,
}
```

What can be picked: nothing, where the player starts, a box, a placed
model, a stop on the tour, a marker, or a lot of the city (its index in
the city's plan).

## Pick

```fun
pub compound Pick {
  PickKind kind;
  num      index;
}
```

## pick_none

```fun
pub fun pick_none() Pick
```

## EditDoc

```fun
pub compound EditDoc {
  Scene    scene;
  str      path;
  str      settled;
  str      saved;
  Vec<str> undo;
  Vec<str> redo;
  flag     changing;
}
```

The scene being edited and its history. Each change pushes the scene as
it last settled, as TOML, so undo puts that back; the scene settles
once nothing is being dragged or typed.

### EditDoc.change

```fun
pub change()
```

Marks the start of a change, so undo can go back to before it. A
change already under way is the same change.

### EditDoc.settle

```fun
pub settle()
```

Ends the change under way, if any: what the scene is now is what undo
comes back to.

### EditDoc.dirty

```fun
pub dirty() flag
```

Whether the scene differs from the file.

### EditDoc.undo_step

```fun
pub undo_step() flag
```

Goes back one change; false when there's none.

### EditDoc.redo_step

```fun
pub redo_step() flag
```

Goes forward one change undone; false when there's none.

### EditDoc.save

```fun
pub save() str
```

Writes the scene to its file; why it couldn't, or "".

### EditDoc.fresh_name

```fun
pub fresh_name(str base) str
```

A name for a new box no other box has: `base`, or `base` and a number.

### EditDoc.add_box

```fun
pub add_box(Vec3 at) num
```

Adds a plain box standing on the ground at `at`; its index.

### EditDoc.duplicate

```fun
pub duplicate(num i) num
```

Copies box `i` a little to one side; the copy's index.

### EditDoc.delete_box

```fun
pub delete_box(num i)
```

### EditDoc.add_stop

```fun
pub add_stop(Vec3 at) num
```

Adds a stop to the tour at `at`, after the last; its index.

### EditDoc.delete_stop

```fun
pub delete_stop(num i)
```

### EditDoc.add_prop

```fun
pub add_prop(str model, Vec3 at) num
```

Places the model at `model` on the ground at `at`, named after its
file; its index.

### EditDoc.duplicate_prop

```fun
pub duplicate_prop(num i) num
```

Copies prop `i` a little to one side; the copy's index.

### EditDoc.delete_prop

```fun
pub delete_prop(num i)
```

### EditDoc.add_marker

```fun
pub add_marker(str kind, Vec3 at) num
```

Adds a marker of `kind` at `at`, a little above the ground; its index.

### EditDoc.duplicate_marker

```fun
pub duplicate_marker(num i) num
```

Copies marker `i` a little to one side; the copy's index.

### EditDoc.delete_marker

```fun
pub delete_marker(num i)
```

### EditDoc.lot_edit

```fun
pub lot_edit(CityPlan* plan, num lot) num
```

The hand edit to lot `lot` of `plan`, this scene's city's plan, or -1
when it's as the city grew it.

### EditDoc.edit_lot

```fun
pub edit_lot(CityPlan* plan, num lot, LotUse holds, num storeys, CityMaterial wall)
```

Makes lot `lot` of `plan` hold `holds`, a building there `storeys`
high with walls of `wall`, as a hand edit at its middle.

### EditDoc.regrow_lot

```fun
pub regrow_lot(CityPlan* plan, num lot)
```

Puts lot `lot` of `plan` back as the city grew it.

### EditDoc.free

```fun
pub free()
```

## edit_doc_open

```fun
pub fun edit_doc_open(str path) Result<EditDoc, str>
```

Opens the scene at `path` for editing.

## EditOptions

```fun
pub compound EditOptions {
  str      scene;
  Vec<str> play;
  str      select;
  num      frames;
  str      shot;
}
```

How the editor opens: the scene file, the command that plays it, a box
or model to select to begin with (by name, or "") or a city's lot (as
"lot:X,Z", the lot holding that point), and for a run that stops by
itself, how many frames and where the last is saved.

## edit_options

```fun
pub fun edit_options(str scene) EditOptions
```

## edit_run

```fun
pub fun edit_run(EditOptions o, str* why) num
```

Opens the editor on `o.scene` and runs it until its window closes; the
exit code: 0, or 3 when no window could open, with why in `why`.
