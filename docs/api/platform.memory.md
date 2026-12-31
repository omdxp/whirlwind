<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.memory

How much memory the machine has, what this program holds of it and what
everything else does. What a GPU has is told the same way, by its driver.

## MemoryUse

```fun
pub compound MemoryUse {
  f32 used;
  f32 others;
  f32 whole;
}
```

In megabytes; `whole` is 0 where the machine won't say.

## machine_memory

```fun
pub fun machine_memory() MemoryUse
```

What the machine's memory is given to just now.
