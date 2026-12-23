# Profiling

F3 in a game, and in `ww walk`, shows where each frame's time goes, over
the last four seconds of frames:

- a graph of how long each frame took, against the time a frame has at
  60 and at 30 a second;
- the slowest zones on the CPU;
- the slowest passes on the GPU, from the render graph's timers on
  Vulkan;
- played together, the bytes and packets a second each way, the round
  trip, the share of packets lost and the size of the latest snapshot.

`-profile` shows it from the start and prints a summary when the game
ends. `-trace FILE` writes every frame's zones and passes as a trace that
[Perfetto](https://ui.perfetto.dev) or `chrome://tracing` opens.

## Zones

The frame loop times starting, stepping, drawing and showing each frame;
the game runtime times its gameplay, player, physics, server, client,
prediction and drawing inside those. Gameplay times its own the same way:

```fun
ProfZone z = prof_zone("pathfinding");
find_paths(g);
z.end();
```

A zone opened inside another is shown inside it.

## GPU passes

Every render pass is timed on the GPU. The 3D scenes take `-profile` too,
and print each pass's average time when they end, which is how the
renderer's paths are compared: `ww dense -profile`, against `ww dense
-profile -paths mesh-shaders=fallback`, shows what mesh shaders save on
that GPU.
