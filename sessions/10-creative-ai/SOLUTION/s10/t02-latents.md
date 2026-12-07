# t02 — the latent is where generation happens (idea 1)

Script asked from Claude Code and run on the numbers from the lesson:

```python
px = 256 * 256 * 3            # one 256x256 RGB image, values per channel
lat = 32 * 32 * 8             # the latent grid Stable Diffusion trains on
ratio = px / lat
clip = 1920 * 1080 * 3 * 30 * 30   # 30 s of 1080p at 30 fps, RGB, 3 bytes/pixel
print(px, lat, ratio, clip, round(clip / 1e9, 2))
```

Output:

```
pixels 196,608 values
latents 8,192 values
ratio 24.0
raw 30s 1080p30 rgb bytes 5,598,720,000 = 5.6 GB
```

**Why the diffusion model trains on the latents and not on the pixels:** the 256×256×3
image is 196,608 values and the 32×32×8 latent grid is 8,192 values — 24× fewer numbers
to model — so the heavy generation happens in the compressed latent space and a decoder
blows it back up to pixels.

**Why nobody trains on raw video:** one 30-second 1080p 30 fps RGB clip is
5,598,720,000 bytes ≈ 5.6 GB for a single training example, which is infeasible — so the
team learns its own compressor, an autoencoder, and trains the diffusion model on the
compressed representation it produces.
