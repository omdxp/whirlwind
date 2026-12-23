<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.logs

The engine's log: structured records through `std.log`, each a message
and fields, with the time, named for what logs them, and written out at
once, so a dedicated server's log read while it runs is up to date.

## logs_for

```fun
pub fun logs_for(str name) Logger
```

A logger for `name`, keeping records from `Info` up.

## log_now

```fun
pub fun log_now(LogRecord record)
```

Writes `record` and flushes, so whatever reads the output sees it now.
