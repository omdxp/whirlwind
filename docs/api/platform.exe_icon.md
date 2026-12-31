<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.exe_icon

Putting an icon into a Windows program, where Explorer, shortcuts and
the taskbar read it from.

## stamp_exe_icon

```fun
pub fun stamp_exe_icon(str exe, Vec<Image>* images) str
```

Has the Windows program at `exe` show `images`, one icon at several
sizes; why it couldn't, or "".
