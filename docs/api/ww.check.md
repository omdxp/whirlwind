<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.check

`ww check`: what CI asks of the frames scenes save. A frame must be a
picture, not blank, black or washed out; and two frames of the same view
drawn different ways, by a fast path and its fallback or by the raster
paths and the path-traced reference, must agree. They're compared over a
grid of blocks, so noise, anti-aliasing and a pixel's shift even out, each
scaled to the same mean brightness first, so how far exposure has adapted
doesn't count, only where the light falls and its colour. And a
tutorial's code must be what the game it builds is made of.

## picture_flaw

```fun
pub fun picture_flaw(Image* p) str
```

Why `p` isn't a picture: its brightness barely varies, or it's all but
black or white; "" when it is one.

## picture_difference

```fun
pub fun picture_difference(Image* a, Image* b) Result<f32, str>
```

How far `a` and `b` are apart: the mean difference of their blocks'
colours, each frame scaled to a mean brightness of a half, so 0 is the
same picture and 0.1 a tenth of that brightness off on average. An
error when they aren't the same size.

## run_check

```fun
pub fun run_check(str what, Vec<str>* files, f32 within) num
```

Runs `ww check picture FILE...`, `ww check same A B -within T` or `ww
check tutorial MD DIR`.
Returns the exit status: 0 when every check passed.

## CodeBlock

```fun
pub compound CodeBlock {
  str language;
  str text;
}
```

A fenced block of code in Markdown: the language its opening fence
names, and its lines.

## code_blocks

```fun
pub fun code_blocks(str markdown) Vec<CodeBlock>
```

Every fenced block of code in `markdown`, in order.

## run_tutorial_check

```fun
pub fun run_tutorial_check(str md, str dir) num
```

Runs `ww check tutorial MD DIR`: builds the game in `dir` as the
tutorial at `md` does, each whole file it shows written there and each
addition added to its file, and checks every other piece of Fun it
shows is in a file it wrote, as written. Returns the exit status.
