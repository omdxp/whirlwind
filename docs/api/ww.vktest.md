<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.vktest

The `ww vk` scene: the spinning triangle `ww gl` draws, drawn through
Vulkan from the same shader source. It proves the Vulkan loader, an
instance, the window's surface, a device, the swapchain, dynamic
rendering, a pipeline and a vertex buffer all work on this machine.

## VkStats

```fun
pub compound VkStats {
  // Frames drawn, or -1 when no window or no Vulkan was found.
  num frames;
  str device;
  u32 api_version;
  // Why Vulkan couldn't start, or what failed after it did.
  str error;
}
```

What `run_vk` reports back.

## run_vk

```fun
pub fun run_vk(num frames, str shot) VkStats
```

Opens a window and spins a triangle through Vulkan for `frames` frames, or
until the window closes when `frames` is 0, saving the last frame to
`shot` when it isn't empty.
