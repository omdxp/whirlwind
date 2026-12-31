<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.shared_images_vk

The images models share on the GPU, kept at the size the player's asked
for: how many times each is halved from its file's, one made smaller from
the levels it already has, and one made larger read from its file again
on threads of its own while frames go on.

## bytes_key

```fun
pub fun bytes_key(u8* data, num len) u64
```

A hash of `len` bytes, eight at a time, to tell images' files apart by.

## SharedImage

```fun
pub compound SharedImage {
  u64      key;
  num      length;
  u32      format;
  GpuImage image;
  f32[3]   mean;
  num      users;
  // The size its file has it.
  num      width;
  num      height;
  // How many times it's been halved from that, the cutoff its levels were
  // made for, 0 for none, and the file it's read from again at another
  // size, `from` bytes in, or nil.
  num      less;
  f32      cutoff;
  str      file;
  num      from;
  // Whether it's being read again, and whether it can't be.
  flag     reading;
  flag     stuck;
}
```

An image on the GPU that every model holding the same one shares, found
by a hash of its file, its length and the format it's read in; its mean
colour, and how many models hold it.

### SharedImage.wants

```fun
pub wants(num asked) num
```

How many times it's to be halved for textures halved `asked` times.

### SharedImage.misfits

```fun
pub misfits(num asked) flag
```

Whether it's not the size it should be with textures halved `asked`
times, and can be made it.

### SharedImage.smaller

```fun
pub smaller(VkContext* c, raw* cmd, num more) Result<GpuImage, str>
```

An image like it halved `more` times over, from its own smaller levels,
recorded into `cmd`: its first is what they were copied from still.

## DecodedImage

```fun
pub compound DecodedImage {
  Image  pixels;
  flag   ok;
  // The size its file has it.
  num    width;
  num    height;
  f32[3] srgb_mean;
  f32[3] plain_mean;
}
```

One of a model's images as pixels, when it could be read, and what its
colour comes to on the whole, linear, read as sRGB and as it is.

### DecodedImage.read

```fun
pub read(ModelImage* file, num halvings, flag seen)
```

Reads `file` into it, unless it's been read, halved `halvings` times as
a colour that's `seen` or as numbers.

## halvings_of

```fun
pub fun halvings_of(num width, num height, num asked) num
```

How many of `asked` halvings a `width` by `height` texture's put through.

## halvings_at

```fun
pub fun halvings_at(Level level) num
```

How many times textures are halved kept as `level` says.

## ImageRead

```fun
pub compound ImageRead {
  num     at;
  u64     key;
  num     less;
  flag    ok;
  Image   pixels;
  // Every level, one after another, when `cut`.
  flag    cut;
  Vec<u8> levels;
}
```

An image read from its file again: which of those shared it is, by its
place and key, halved `less` times, as pixels or, cut out by alpha, as
every level it has.

### ImageRead.free

```fun
pub free()
```

## ImageReader

```fun
pub compound ImageReader {
  JobSystem* threads;
  ReadsDone* shared;
  // Those asked for and not taken yet.
  num        ahead;
}
```

Reads images again on threads of its own.

### ImageReader.ready

```fun
pub ready() flag
```

Whether another may be asked for yet.

### ImageReader.ask

```fun
pub ask(SharedImage* s, num at, num less)
```

Starts reading `s`, the one at `at` of those shared, halved `less`
times.

### ImageReader.waiting

```fun
pub waiting() flag
```

Whether any's been read and not taken.

### ImageReader.take

```fun
pub take(ImageRead* out) flag
```

One that's been read into `out`; false when there's none yet.

### ImageReader.free

```fun
pub free()
```

## image_reader_new

```fun
pub fun image_reader_new() ImageReader*
```
