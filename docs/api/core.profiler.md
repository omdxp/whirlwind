<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.profiler

A frame profiler: where each frame's time went on the CPU, zone by named
zone, and on the GPU, pass by pass, and what the network carried, kept
for the last few seconds of frames so an overlay can draw them, and
written as it goes, when asked, to a trace a trace viewer opens
(Perfetto, or chrome://tracing).

Zones nest: `prof_zone("physics")` starts one and the `ProfZone` it gives
back ends it, as `defer z.end();` does at the end of a block. There is
one profiler a program, `profiler()`, and zones only count while it is
on and only on the thread that runs the frames.

## PROF_FRAMES

```fun
pub const num PROF_FRAMES = 240;
```

Frames kept for the overlay: four seconds at 60 a second.

## ProfSpan

```fun
pub compound ProfSpan {
  str name;
  num depth;
  num start_ns;
  num end_ns;
}
```

One timed zone of a frame: its name, how deep in other zones it sat,
and when it started and ended, in nanoseconds on the monotonic clock.

## ProfPass

```fun
pub compound ProfPass {
  str name;
  f64 ms;
}
```

A GPU pass's time in one frame, in milliseconds.

## ProfNet

```fun
pub compound ProfNet {
  flag on;
  num  packets_out;
  num  packets_in;
  num  bytes_out;
  num  bytes_in;
  f64  round_trip;
  f64  loss;
  num  snapshot_bytes;
  num  objects;
}
```

What the network carried in one frame: packets and bytes each way, the
round trip, the share of packets lately lost, the size of the last
snapshot of the world sent or received, and how many objects it covers.

## prof_net_none

```fun
pub fun prof_net_none() ProfNet
```

## ProfFrame

```fun
pub compound ProfFrame {
  num           start_ns;
  num           end_ns;
  Vec<ProfSpan> spans;
  Vec<ProfPass> passes;
  ProfNet       net;
}
```

One frame: when it started and ended, its zones in the order they
started, its GPU passes, and its network.

### ProfFrame.ms

```fun
pub ms() f64
```

## Profiler

```fun
pub compound Profiler {
  flag           on;
  // The last `PROF_FRAMES` frames, oldest overwritten, `next` the slot the
  // coming frame fills and `count` how many are kept.
  Vec<ProfFrame> frames;
  num            next;
  num            count;
  // The frame being recorded, its zones still open (by their place in its
  // spans), and whether one is under way.
  flag           in_frame;
  Vec<num>       open;
  // Where the trace goes, when one is written: the file, and whether an
  // event has been written yet.
  File           trace;
  flag           tracing;
  flag           traced_any;
  num            trace_started_ns;
}
```

### Profiler.start

```fun
pub start(str trace_path) str
```

Starts profiling; with `trace_path`, also writes a trace there as
frames end. Why it couldn't, or "".

### Profiler.frame_begin

```fun
pub frame_begin()
```

Starts recording a frame.

### Profiler.gpu_pass

```fun
pub gpu_pass(str name, f64 ms)
```

Notes a GPU pass's time, from a frame or two before, in the frame being
recorded.

### Profiler.network

```fun
pub network(ProfNet net)
```

Notes what the network carried in the frame being recorded.

### Profiler.frame_end

```fun
pub frame_end()
```

Ends the frame being recorded, closing any zone still open, and keeps
it; writes it to the trace when there is one.

### Profiler.frame

```fun
pub frame(num i) ProfFrame*
```

The `i`th frame kept, oldest first.

### Profiler.stop

```fun
pub stop()
```

Finishes the trace, when one is being written, so it opens.

### Profiler.frame_ms

```fun
pub frame_ms(f64* average, f64* longest)
```

Over the frames kept: the average and longest frame, in milliseconds.

### Profiler.zone_averages

```fun
pub zone_averages(Vec<str>* names, Vec<f64>* ms)
```

The average time each zone named in the frames kept took a frame, in
milliseconds, the outermost zones only once each, slowest first: as
name and time in `names` and `ms`.

### Profiler.pass_averages

```fun
pub pass_averages(Vec<str>* names, Vec<f64>* ms)
```

The same for the GPU's passes.

### Profiler.network_rates

```fun
pub network_rates(ProfNet* out)
```

The network over the frames kept: bytes a second each way, packets a
second each way, and the newest round trip, loss and snapshot.

### Profiler.summary

```fun
pub summary() str
```

The frames kept, as lines of text: how long a frame took, each zone
and pass a frame, slowest first, and the network.

## profiler

```fun
pub fun profiler() Profiler*
```

The program's profiler, off until `start`.

## ProfZone

```fun
pub compound ProfZone {
  num at;
}
```

A zone being timed; `end` stops it.

### ProfZone.end

```fun
pub end()
```

Stops timing the zone, and any started inside it still open.

## prof_zone

```fun
pub fun prof_zone(str name) ProfZone
```

Starts timing the zone `name` in the frame being recorded, inside any
zone still open. The name is kept, not copied: a string that lives as
long as the program, as a literal does.

## ms_text

```fun
pub fun ms_text(f64 ms) str
```

`ms` milliseconds to two places, as text shows them: "0.07".
