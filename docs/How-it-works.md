# How it works

The detector compares a frame with its neighbors. It looks for a large change followed within one or two frames by a return to a similar picture. An intentional flash can satisfy this rule. A wrong picture at a scene cut can fail it.

## From pixels to 64 bits

1. **Read brightness.** For supported YUV and grayscale formats, the filter takes the upper eight significant bits of each luma sample. For packed RGB, it computes `(9798*R + 19235*G + 3735*B + 16384) >> 15`. It ignores alpha.
2. **Average the image.** Each cell of a 32 × 32 thumbnail represents the area under it. Fractional edge pixels contribute in proportion to their coverage.
3. **Compute the low frequencies.** The filter calculates the lowest 8 × 8 coefficients of an orthonormal two-dimensional DCT-II. It sets the DC coefficient, which represents mean brightness, to zero and averages all 64 coefficients.
4. **Pack the hash.** A coefficient strictly above that average sets a bit. Column zero occupies the least significant bit of each byte. Row zero becomes the most significant byte. With `hash=1`, the filter writes the value as 16 hexadecimal digits.

A perfectly flat picture produces a zero hash. Uniform black and white frames can therefore appear identical to the detector.

## Decision rules

Let `d(A,B)` count the differing bits in two hashes. This Hamming distance ranges from 0 to 64. In the sequences below, `A` is the preceding frame, `B` is the frame after the candidate interval, and `X` and `Y` are the frames under review.

For a single frame, `A X B`, all three conditions must hold.

- `d(A,X) > threshold`
- `d(X,B) > threshold`
- `d(A,B) <= match`

If the single-frame test fails and `maxframes=2`, the filter considers `A X Y B`.

- `d(A,X) > threshold`
- `d(X,Y) <= pair`
- `d(A,B) <= match`
- When `d(X,Y) > 0`, the exit must also satisfy `d(Y,B) > threshold`. Identical interior hashes skip this last check.

With the defaults, entry must exceed 16 bits and return can be at most 8 bits. Frames 179–182 of `delivery.mp4` measure 24 on entry, 3 within the pair, 31 on exit and 4 on return. The default `pair=0` rejects the pair. Setting `pair=3` admits it.

## Timing and boundaries

The filter keeps the preceding hash and holds the candidate frame while waiting for up to two later frames. At 60 fps that lookahead spans about 33 ms. Setting `maxframes=1` reduces it to one frame.

Each event is tagged on its first suspect frame. Every frame passes through in order with its original timestamp. At end of stream the filter tests any remaining candidates with enough context and forwards the queued frames. The first and last pictures cannot be events themselves because the decision needs a picture on each side.

---

[Guide home](Home.md) · [Visual review](Visual-review.md) · [Testing](Testing.md)
