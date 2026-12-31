<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.lagcomp

Lag compensation: judging what a player hit by what that player saw.
A client draws other players a little in the past (between two
snapshots, see `ReplicationClient.moment`), so by the time its shot
reaches the server, everyone has moved on. The server keeps where each
object was over the last couple of seconds, and checks the shot against
where they were at the moment the client was drawing, which the client
sends with the shot as a tick with a fraction.

A client can only claim a moment so far back (`max_rewind` ticks), so
lagging deliberately buys nothing past that.

## PoseHistory

```fun
pub compound PoseHistory {
  Vec<PoseFrame> ring;
  // The newest tick recorded.
  num            newest;
  // The furthest back a moment may be rewound, in ticks.
  num            max_rewind;
}
```

### PoseHistory.begin

```fun
pub begin(num tick)
```

Starts recording `tick`, over whatever its slot held before.

### PoseHistory.record

```fun
pub record(num id, Vec3 at)
```

Records object `id` at `at` in the tick begun last.

### PoseHistory.at

```fun
pub at(num id, f64 tick) Option<Vec3>
```

Where object `id` was at `tick`, which may fall between two ticks,
pulled forward to `max_rewind` ticks back at most; none when it
wasn't recorded then.

### PoseHistory.free

```fun
pub free()
```

## pose_history

```fun
pub fun pose_history(num ticks, num max_rewind) PoseHistory
```

History of the last `ticks` ticks, rewinding at most `max_rewind`.

## ray_hits_sphere

```fun
pub fun ray_hits_sphere(Vec3 from, Vec3 dir, f32 reach, Vec3 center, f32 radius) flag
```

True when the ray from `from` along the unit direction `dir`, no
longer than `reach`, passes within `radius` of `center`.
