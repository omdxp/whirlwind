<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.exe_window

Making a Windows program one that opens no console beside its window.

## without_console

```fun
pub fun without_console(str exe) str
```

Has the Windows program at `exe` open no console when it's started from
the desktop; why it couldn't, or "".
