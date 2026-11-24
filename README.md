# Whirlwind

A 2D and 3D game engine written in [Fun](https://github.com/omdxp/fun).

## Building

Whirlwind builds on macOS, Linux and Windows. It needs `fun` on `PATH` and
uses raylib for now, fetched as a static library:

```sh
bash scripts/fetch-raylib.sh
fun build
./fun-out/bin/ww demo
```

Per platform:

- **macOS**: nothing else to install.
- **Linux**: X11 and OpenGL development packages, for example on Ubuntu
  `sudo apt-get install libx11-dev libgl1-mesa-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev`.
- **Windows**: the MSVC toolchain (a Developer Command Prompt or `vcvars64.bat`),
  with the script run from Git Bash.

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the last
one, which is how CI runs it.

## License

MIT, see [LICENSE](LICENSE).
