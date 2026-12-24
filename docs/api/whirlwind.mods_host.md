<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.mods_host

The mod runtime this build uses. Games hold a `ModRuntime` and call it
directly: the runtime is chosen here, at build time, and each one still
implements the `Mods` shape, so the compiler checks it keeps the
contract, and changing runtimes is changing this alias.

## ModRuntime

```fun
pub als ModRuntime = WamrMods;
```

## mod_runtime

```fun
pub fun mod_runtime() ModRuntime
```

No mods loaded yet.
