<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.mannequin

A plain body built over any skeleton, for motion with no character of
its own, such as a motion capture: a tapered limb along each bone, its
thickness from what the bone's joint is called, a head where the neck
ends, and each part bound wholly to the joint it hangs from, so the
skeleton's poses move it as a skinned model.

## mannequin

```fun
pub fun mannequin(Skeleton* skeleton, Vec<str>* names, Vec3 color) Model
```

A body over `skeleton` at rest, its joints named `names`, as a skinned
model in plain `color`. The skeleton is copied in, its clips left to the
caller.
