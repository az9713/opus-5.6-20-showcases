# Report: showcase 3, giant objects

## Result
- Film: `final/giant-objects.mp4`, 30.0 s, 900 frames, 1280 x 720, 30 frames per second, 62.8 MB. Six shots of 5 s.
- Comparison pictures: `final/compare-shot1.jpg`, `-shot3`, `-shot4`, `-shot5` (reference left, film right), `final/shots-2-and-6-no-reference.jpg`, `final/seconds.jpg`, `final/greybox.jpg`, `final/turntable.jpg`.
- The film does not equal the reference pictures. The list of differences is below.
- `./make_all.sh` rebuilds the film and the comparison pictures. It does not rebuild two check sheets. Commands for these: `./bl.sh engine=wb every=50 out=out/wb` (grey-box) and `./bl.sh asset=iron out=out/turn` (one asset, 4 views), then `sheet.py`.

## Render time
- GPU: NVIDIA GeForce RTX 3050 Laptop GPU (4 GB), Cycles with OptiX.
- Final render: 3 blocks of 38.1, 38.1 and 36.9 min = **113 min** (estimate: 164 to 180 min). Shots 1 to 5: 32 samples. Shot 6: 48 samples.
- Draft: 824 s (13.7 min) for 300 frames. I did not add up the time of the test pictures.
- Total time from start to this report: about 7 hours. The final render waited 132 min in total for the GPU lock (74 + 20 + 38 min).
- The final PNG frames were in `frames/` (**1.4 GB**). They were deleted after the check, with the approval of the project owner.
- Cost: USD 45.12 at the time of this report (from `usage.py`, text `agent-ashow03`).

## Time estimate (written before the final render)
Final quality: 1280 x 720, Cycles OptiX, 32 samples (48 in shot 6), adaptive sampling 0.02, OpenImageDenoise. Measured times for one frame (at least 3 frames of each shot; other programs used the GPU at the same time):

| Shot | Seconds for one frame | 150 frames |
|---|---|---|
| 1 | 10.5 to 14.3, mean 12.9 | 32 min |
| 2 | 9.0 to 14.2, mean 12.5 | 31 min |
| 3 | 7.8 to 11.2, mean 9.5 | 24 min |
| 4 | 13.1 to 17.7, mean 15.4 | 39 min |
| 5 | 7.5 to 10.7, mean 8.6 | 22 min |
| 6 | 4.6 with 32 samples, about 6.5 with 48 | 16 min |

Total: 164 min. With 10 % margin: 180 min. The limit is 3 hours of GPU time.

## Memory
Blender 5.3 does not write a peak value for GPU memory in its render messages. I read the value of `nvidia-smi` each 5 s during the final render instead. This value is for the complete GPU, thus it includes other programs. Samples during the three render blocks: 915. Mean 2,391 MiB, 95 % of the samples below 2,874 MiB, maximum 3,392 MiB.

| Shot | Median MiB | Maximum MiB | Samples above 3,277 MiB (3.2 GB) |
|---|---|---|---|
| 1 | 2,278 | 3,076 | 0 |
| 2 | 2,431 | 3,392 | 7 |
| 3 | 2,477 | 2,891 | 0 |
| 4 | 2,460 | 3,357 | 1 |
| 5 | 2,252 | 2,789 | 0 |
| 6 | 2,006 | 2,254 | 0 |

The total for the GPU was above 3.2 GB in 8 of 915 samples. I did not measure how much of this was Blender, thus **the 3.2 GB limit is not proved for shots 2 and 4**. No render failed because of memory.

## Compare rounds
There were 5 rounds and 1 last comparison with the final film. All six shots were looked at in each round, but `NOTES.md` does not have three differences for each shot in each round:
- Shots 1, 3 and 5: three differences in 5 entries (rounds 1 to 4 and the last comparison).
- Shots 2, 4 and 6: three differences in 3 entries only (rounds 1, 2 and the last comparison). **This is below the ordered minimum of 4 rounds.** The other entries have 0 to 2 differences.

Shots 2 and 6 have no reference frame. I compared them with the text of the prompt.

## Tests
| Test | Result |
|---|---|
| `ffprobe` of the film | PASS: 1280 x 720, 900 frames, 30/1, 30.000 s, H.264 yuv420p, AAC 48 kHz stereo |
| Pop test on the 900 PNG frames (`jump.py`: change against the 8 adjacent frames, cuts excluded) | PASS: 0 pops, 0 black frames |
| Pop test on the 900 frames of the MP4 | PASS: 0 pops, 0 black frames |
| Sound: 5 needle hits at 10.74, 11.74, 12.74, 13.74, 14.74 s | PASS (check in `sound.py`) |
| Sound level | mean -17.8 dB, maximum -1.5 dB, no clipping |
| One picture for each second of the film | looked at: all 30 show the correct shot and object (`final/seconds.jpg`) |
| GPU memory below 3.2 GB for each shot | NOT PROVED for shots 2 and 4 (see "Memory") |

The pop test compares small grey pictures (160 x 90). It does not find small faults, for example a flicker of single trees.

## Honest list: what is worse than the reference
**Shot 1 (03-a).** The waves in the reference have more height variation and thinner foam. My iron has a simpler side form: it is almost straight, the reference has a curved shell. My sky has less contrast. The steam has little internal structure. The braid on the cable shows as triangles, not as a fine weave. The flat water behind the iron shows as horizontal lines; the reference shows a clear smooth area.
**Shot 3 (03-b).** In the reference the rope makes loops around the rims, and the rock has folds at each stitch. My rope is a simple zigzag, and a narrow gap stays open below it. My dust is mostly a band at the right side of the sole, with a smaller cloud at the left side. The plateau shows a repeated pattern of erosion marks that look like feathers; the reference does not have it. My ground has one main colour; the reference has more colour zones. The river is less visible.
**Shot 4 (03-c).** The reference is nearer to the village, and its trees have visible leaves and trunks. My near trees look like groups of balls. The fog of the reference is brighter and has more small billows. The houses of my village stand in rows along the roads; the reference has irregular groups. My birds are white and larger than real birds. The tube of my head has no hose with rings and no red lamp.
**Shot 5 (03-d).** The reference has a longer opening that follows a curve; my opening is symmetrical, and its far end has an angular shape. My ice towers are similar in size, thus they look regular. The meadow of the reference has more plants. My zipper teeth are bars; the teeth of the reference have a visible head and socket.
**Shot 2 (no reference).** The snow sheet looks like felt with 6 m points. It has no small wrinkles. The edge of the snow in front is a clean line. At the start of the shot the sheet is already lifted, thus the film does not show the valley fully covered.
**Shot 6 (no reference).** The gas flames are smooth cones. They do not divide or curl. The match flame is pale. The sun disc loses most of its texture at the end because it is very bright.

## Open choices that I made
- Place of each shot: see the table in `NOTES.md`. Shots 2 to 6 use real elevation data with added erosion and fine relief.
- Shot 2: the giant object is a wooden clothes peg. Shot 4: the bristles are part of the head.
- Haze is a formula in each material, not a volume. Fog, steam, dust and snow powder are real volumes (OpenVDB grids).
- The snow sheet is a cloth simulation (56,726 points, 246 frames). It is calculated one time and stored.
- Birds in shot 4 have a wing width of 19 m. Birds of the correct size are not visible at this distance.
- Sound: synthesis only, no recordings. I did not listen to it (no sound output is permitted). I checked the levels and the times of the events.
- Texture size: colour and relief textures are 2K. The three skies were downloaded at 8K; the film uses them at 2048 x 797 (picture) and 1024 x 512 (light).
- 1280 x 720, not 1920 x 1080, because of the limit of 3 hours.

## Not done
- The draft has 300 frames (every third frame), not 900.
- No peak memory value from Blender; only the value for the complete GPU.
- Turntable: the sheet has 7 objects (burner, iron, match, peg, sewing foot, vacuum head, zipper). The boat was looked at, but it is not in the sheet. The cabin, village, trees, tents and birds have no turntable.
- No sound check by ear.
- No render on a second computer. `make_all.sh` was not run from zero in one operation; each of its steps was run separately.
- No physical simulation of rocks: they fly on a parabola and do not collide with the ground. In shot 5 the ice blocks stop at the level of the meadow.

## External code, tools, data and published formulas
| Item | Author or source | Use |
|---|---|---|
| Blender 5.3 with Cycles, AgX view, Workbench | Blender Foundation; AgX by Troy Sobotka and contributors | models, render, grey-box |
| OptiX, OpenImageDenoise | NVIDIA; Intel | ray tracing, noise removal |
| OpenVDB (Python module in Blender) | Academy Software Foundation, DreamWorks Animation | volumes |
| NumPy, SciPy, Numba, Pillow, OpenCV | their open source projects | CPU steps, contact sheets, HDRI files |
| FFmpeg, x264 | FFmpeg project, VideoLAN | grade, bloom, film file |
| Helper scripts `bl.sh, film.sh, join.sh, post.sh, sheet.py, jump.py` and the base of `render.py` and `kit.py` | build 14 of this project | copied, then changed |
| Text of the iron plate | font that is built into Blender (`Bfont Regular`); I did not find its author | name HALVORN |
| Elevation tiles | AWS Terrain Tiles (Mapzen / Tilezen); USGS, EU Copernicus and others | terrain; see `SOURCES.md` |
| 8 textures and 3 skies (CC0) | Poly Haven: Rob Tuytel, Dario Barresi, Rico Cilliers, James Ray Cock, Jenelle van Heerden, Greg Zaal, Jarod Guest, Sergej Majboroda and the others in `SOURCES.md` | materials, light |
| JONSWAP wave spectrum | K. Hasselmann and others, 1973 | sea |
| Ocean surface with inverse FFT, foam from the Jacobian | J. Tessendorf, "Simulating Ocean Water", 2001 | sea, foam |
| Droplet erosion of a height map | H. T. Beyer, 2015 (rewritten) | terrain relief |
| Gradient noise; sum of octaves | K. Perlin, 1985 | terrain, volumes |
| Cellular noise | S. Worley, 1996 | ice towers, cracks |
| Position based dynamics | M. Mueller, B. Heidelberger, M. Hennix, J. Ratcliff, 2007 | snow sheet |
| Height fog as a closed formula (integral of an exponential density along a ray) | well-known result; published for graphics by C. Wenzel (2006) and I. Quilez | haze |
| Cubic Hermite curves, smoothstep, k-d tree | standard mathematics; SciPy `cKDTree` | object paths, masks, contact lines |

The model of the Earth curvature uses a radius of 6,371 km and a refraction factor of 1.16.
