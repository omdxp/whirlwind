// What a map in relief is drawn from, 128 bytes of it.
layout(push_constant) uniform Push {
  // The corners of what it's drawn over, left and bottom, right and top.
  vec4 box;
  // Where it's seen from, and half how tall that sees, as a tangent.
  vec4 eye;
  // The way right of there, and how much wider it sees than tall.
  vec4 right;
  // The way it looks, and whether it's drawn round.
  vec4 forward;
  // The map's corner, how wide a cell is, and the seconds water's run for.
  vec4 world;
  // Its cells across and down, its lowest height and the metres over that.
  vec4 sizes;
  // The way to the sun, or the moon, and how far night has come.
  vec4 sun;
  // The height snow lies down to, how far leaves have turned, how much of
  // it is there, and the rays a side of each pixel is seen by.
  vec4 look;
} push;
