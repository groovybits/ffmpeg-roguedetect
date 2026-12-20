# How it works

RogueDetect looks for a picture that briefly interrupts a shot, followed by a return to a similar view. A normal cut usually fails the return test because the new shot continues. An intentional flash can pass all the checks, so the filter marks candidates for review and leaves the pictures intact.

## From pixels to 64 bits

1. **Read brightness.** For supported YUV formats the filter uses stored luma. It takes the upper eight significant bits of higher-depth samples. For packed RGB it computes grayscale with `(9798*R + 19235*G + 3735*B + 16384) >> 15`. Alpha is ignored.
2. **Build a thumbnail.** Each of the 32 × 32 cells averages the area it covers, weighting fractional edge pixels by coverage.
3. **Measure structure.** An orthonormal two-dimensional DCT-II gives the lowest 8 × 8 frequency coefficients. The filter zeros the DC coefficient, which represents average brightness, then computes the mean of all 64 values.
4. **Pack the hash.** A coefficient strictly above the mean sets a bit. Column zero occupies the least significant bit of each byte. Row zero becomes the most significant byte. The optional `hash=1` output uses 16 hexadecimal digits.

## The decision rules

Let `d(A,B)` be the count of set bits in the XOR of the two hashes. This Hamming distance ranges from 0 to 64. Let `A` be the preceding frame and `X` the first candidate.

**One frame.** For the sequence `A X B`, all three conditions must hold.

- `d(A,X) > threshold`
- `d(X,B) > threshold`
- `d(A,B) <= match`

**Two frames.** If the single-frame test fails and `maxframes=2`, the filter evaluates `A X Y B`.

- `d(A,X) > threshold`
- `d(X,Y) <= pair`
- `d(A,B) <= match`
- If `d(X,Y) > 0`, the exit must also satisfy `d(Y,B) > threshold`. Identical interior hashes skip this last check.

In the delivery fixture, frames 179–182 have distances of 24 on entry, 3 within the pair, 31 on exit and 4 on return. The default `pair=0` rejects the pair. Setting `pair=3` admits it.

## Timing

The filter retains the preceding hash and buffers up to two future pictures, about 33 ms at 60 fps. Setting `maxframes=1` halves the lookahead. It tags only the first suspect frame and passes every frame through in order with its original timestamp. It drains the queue at end of stream. An event needs a picture on each side to establish a return.

---

[Guide home](Home.md) · [Visual review](Visual-review.md) · [Testing](Testing.md)
