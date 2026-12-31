<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.props

Models placed in scenes: how big each model is, read once however many
worlds and programs ask, the still box a solid one stands in, and the
models a renderer has uploaded to draw them.

## prop_model_load

```fun
pub fun prop_model_load(str path) Result<Model, str>
```

Loads the model at `path` (a source model or its cooked form, as
`model_file` finds it).

## prop_bounds

```fun
pub fun prop_bounds(str path, Vec3* lo, Vec3* hi) str
```

The bounds of the model at `path`, in its own space; why they couldn't
be had, or "".

## prop_box

```fun
pub fun prop_box(SceneProp* pr, Vec3 lo, Vec3 hi, Vec3* middle, Vec3* size)
```

The box a prop whose model spans `lo` to `hi` fills in the world: its
middle and full size, turned as the prop is.

## PropModels

```fun
pub compound PropModels {
  SceneRenderer* renderer;
  Vec<str>       paths;
  Vec<Model*>    models;
  Vec<ModelId>   ids;
}
```

The models a renderer has uploaded for props, each once, by path.

### PropModels.find

```fun
pub find(str path, str* why) num
```

The uploaded model for `path`, loading it the first time; -1 with why
in `why` when it won't load.

### PropModels.load

```fun
pub load(Scene* scene) str
```

Loads every model `scene`'s props show; why the first that wouldn't
load didn't, or "".

### PropModels.draw

```fun
pub draw(Scene* scene)
```

Draws every prop of `scene` whose model is loaded.

### PropModels.bounds

```fun
pub bounds(str path, Vec3* lo, Vec3* hi) flag
```

The bounds of the loaded model for `path`; false when it isn't loaded.

### PropModels.free

```fun
pub free()
```

## prop_models

```fun
pub fun prop_models(SceneRenderer* r) PropModels
```
