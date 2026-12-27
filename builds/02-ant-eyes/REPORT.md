# Report, showcase 02: the world through the eyes of an ant

## Estimate, written before the full render
Three frames of each shot were timed at 1280x720 with 24 samples and with the GPU lock. The sample limit was then reduced. Model for the new time: 0.8 s fixed + the remaining time in proportion to the samples.

| Shot | Frames | Measured s per frame (24 samples) | Mean | Samples in the film | Estimated s per frame | Estimated min |
|---|---|---|---|---|---|---|
| 1 | 150 | 8.1, 6.0, 6.2 | 6.74 | 20 | 5.75 | 14.4 |
| 2 | 120 | 3.9, 3.2, 3.4 | 3.52 | 16 | 2.61 | 5.2 |
| 3a | 150 | 7.5, 7.0, 7.2 | 7.23 | 16 | 5.09 | 12.7 |
| 3b | 120 | 4.8, 3.3, 4.4 | 4.19 | 16 | 3.06 | 6.1 |
| 4a | 150 | 4.7, 3.8, 3.9 | 4.14 | 16 | 3.03 | 7.6 |
| 4b | 120 | 6.8, 5.8, 5.6 | 6.06 | 16 | 4.31 | 8.6 |
| 5a | 150 | 3.4, 3.8, 18.0 | 8.40 | 12 | 4.60 | 11.5 |
| 5b | 120 | 2.2, 3.2, 4.4 | 3.27 | 16 | 2.45 | 4.9 |
| 6a | 120 | 13.0, 10.4, 9.8 | 11.09 | 12 | 5.94 | 11.9 |
| 6b | 180 | 6.0, 5.5, 5.3 | 5.59 | 16 (film: 20) | 3.99 | 12.0 |
| 7a | 150 | 6.3, 6.8, 8.3 | 7.11 | 16 | 5.00 | 12.5 |
| 7b | 120 | 13.2, 5.7, 8.5 | 9.15 | 18 | 7.06 | 14.1 |

Estimate for 1,650 frames: 2.03 h of GPU time, mean 4.42 s per frame. The limit is 3 h.

## Result
`final/ant-eyes.mp4`: 55.0 s, 1280x720, 30 fps, 1,650 frames, H.264 CRF 16, AAC 48 kHz stereo, 76.1 MB.

- Final render: 1.92 h with the GPU lock, in four blocks (37 min, 38 min, 38 min, 2 min). This is 4.19 s per frame, with scene builds and repeated frames included. The estimate was 2.03 h.
- Other GPU work with the lock: two timing sets (15 min and 4 min) and the draft (15 min).

- GPU: NVIDIA GeForce RTX 3050 Laptop GPU, OptiX. Blender 5.3.0, Cycles.
- Settings: noise limit 0.02, OpenImageDenoise, persistent data, AgX, motion blur 0.5 frame, depth of field, 12 to 20 samples for each pixel.
- GPU memory in the test renders: maximum 637 MiB for one shot (value "Mem" of Cycles). The Windows counter showed 1,121 MiB for my Blender process in one measurement. The full GPU showed a maximum of 3,874 MiB when another Blender build ran at the same time. Limit for each shot: 3.2 GB.
- During the first timing another Blender program also used the GPU, thus its values are not used. The timing in the table had the lock.

## Tests
| Test | Command | Result |
|---|---|---|
| Walk: at least three feet on the ground, a standing foot does not move | `blender -b --factory-startup -P test_gait.py` | Passed. 3 walk speeds, 180 frames each: minimum 3 feet, foot movement 0.000000 mm. |
| Sound at the event times | `python test_sound.py` | Passed. Shoe 29.500 s, sound 29.515 s. Phone 32.833 s, sound 32.850 s. Self-similarity 0.15, thus no loop. |
| File data | `ffprobe` | Passed: 1,650 frames, 30/1, 55.000 s, video and sound. |
| Missing or black frames | `python jump.py frames` | Passed: 0 missing, 0 black. |
| Sudden changes between frames | `python jump.py frames` | One report: frame 1347. I looked at it: a large water drop passes the camera. |
| Lost texture | `python black.py frames .002` | No bad frame in shots 1 to 6b. The reports in shots 7a and 7b are slow changes in dark pictures. |
| One frame per second | `final/one-per-second.jpg` | I looked at all 55 pictures. |
| Master script | `make_all.sh` in an empty copy of the folder | Passed with a small film step (13 frames, 480x270). Shapes and sound are identical to the files of the film. The full film step was not run a second time. |

The walk test checks ants on uneven ground. It does not check the ants that climb on the bear or on the stem.
No person has listened to the sound. I checked it only with numbers.

## Fault found in the render: lost texture
- In some frames the pavement was black: draft frames 1145 to 1199, and frames 602, 729, 730 and 1144 of the final render.
- The cause is not known. It is not only a result of long runs: frames 729 and 730 came about 7 minutes after the start of a new Blender process, and frame 731 of the same process was correct. In the draft and in the final render the fault came at almost the same frame, 1145 and 1144.
- A new process gave a correct picture each time.
- `render.py` compares the black area of each frame with the frame before it, and does a bad frame again in a new process. It rejected frames 602 and 1144 before they became film frames.
- The first limit (1% of the picture) missed frames 729 and 730. The pop test found them, and I rendered them again. The limit is now 0.3% in shots 1 to 6b. `black.py` shows no bad frame in these shots.
- Shots 7a and 7b are dark, thus their limit stays at 1%. A smaller loss there is possible. The pop test shows none.

## Compare rounds
4 to 11 rounds for each shot. `NOTES.md` has the list. A round is one set of stills of the shot that I looked at. The first smoke stills and the timing set are included in the count.
The three largest differences are written for each round, not for each shot. Shots 2, 3b and 6a had 4 rounds, and no written difference in `NOTES.md` is about these three shots alone.

## What is still worse than the reference pictures
Pictures: `final/compare-1.jpg` to `final/compare-4.jpg`. The film does not match the references exactly.

**02-a (face, shot 1)**
1. The mandibles are thin and hidden behind long hairs. The reference shows two broad red mandibles.
2. The colour is more orange. The reference is a darker brown and red.
3. The face has a rough skin with short hairs. The reference has smooth plates with clear grooves. The antennae have no pale edge of light.

**02-b (grass, shot 3a)**
1. The leaves close the sky. The reference shows blue sky and separate thin blades.
2. The viewer antennae are pink and evenly lit. The reference antennae are dark with a bright edge.
3. The ground is a stone field. The reference has a clear path. The dead leaf leaves the picture after about 2 s.
4. The viewer antennae fill more of the picture and stand nearer to the centre than in 02-b and 02-c. They start in the lower corners, but their bend is near half of the picture height.

**02-c (gummy bear, shots 4a and 4b)**
1. The bear is a smooth, even red. The reference has a rough, frosted skin with crumbs and more depth in the light.
2. The pink light on the ground is weaker and only near the bear.
3. The nearest ant is more hairy and less sharp than in the reference.

**02-d (nest, shot 7a)**
1. The glowing piece is an even red with a flat reflection. The reference has a crystal edge and light inside.
2. The red light on the ground stones is weaker.
3. The white root hairs make a dense violet mass. The reference has few, clear hairs on thin red roots.

**Other faults**
- Shot 5a: after the impact the dust hides most of the shoe for about 2 s, and it has straight edges.
- Shot 6b: the splash crowns have the look of thin plastic in some frames.
- Shot 5b: the trouser leg is a dark shape with little detail.
- Shot 7a: one straight root hair crosses the picture near frame 1452.

## Not done, or done in a different way
- Time: the lead accepted about 6 hours with waits. The work took about 8 hours. See "Time and cost".
- Timing at final quality: I timed 3 frames of each shot at 24 samples. The film has 12 to 20 samples, and its time was calculated with a model. Estimate 2.03 h, measured 1.92 h.
- Sound: the shoe, the phone, the far step, the falling piece and the large drops use the times of the animation. The step rates of the ants are fixed numbers. They are not connected to the feet in the picture.
- `make_all.sh` does not make the comparison pictures, the grey-box sheet and the turntable sheet. Its last two lines (tests and the picture for each second) were added after the test from zero.
- Resolution 1280x720, as accepted by the lead.
- The rounds before "time" have no picture with reference and still together.
- `wait.sh`, named in the task, does not exist in build 14.
- The draft was rendered before the last change of the splash material.

## External code, tools, data and published formulas
| Item | Author | Use |
|---|---|---|
| Blender 5.3 with Cycles | Blender Foundation | scenes and render |
| OptiX | NVIDIA | ray tracing on the GPU |
| Open Image Denoise | Intel | noise removal |
| AgX view transform | Troy Sobotka; Blender version by the Blender project | tone curve |
| Python, NumPy, SciPy, scikit-image, OpenCV, Pillow | their projects | shapes, grade, tests |
| FFmpeg with x264 | FFmpeg project, VideoLAN | film file |
| Marching cubes | W. Lorensen and H. Cline, 1987; scikit-image uses the version of T. Lewiner and others, 2003 | meshes from distance fields |
| Signed distance shapes and smooth union | formulas published by Inigo Quilez | ant, bear, shoe |
| Smootherstep curve | Ken Perlin | movements |
| Hermite curves with limited slopes | F. Fritsch and J. Butland | camera curves |
| Tripod gait | known from studies of insect walk | leg movement |
| Render, join, test and sound scripts of build 14 | this project | pattern for `render.py`, `film.sh`, `post.py`, `jump.py`, `sound.py` |
| 3 HDRI, 3 texture sets, 1 leaf | see `SOURCES.md` | light and surfaces |
| Font Segoe UI | Microsoft, installed with Windows | phone screen |

## Open choices for the lead
1. Keep or delete the PNG frames in `frames/` (1,650 files, 2,280 MB).
2. Check the licence of Segoe UI before the film is public.

## Time and cost
- Total time: 478 min (8.0 h) from the `.start` time. This is more than the accepted time of about 6 h.
- Reason: waits for the GPU lock. The final render waited 48, 96, 37 and 14 min before its four blocks. The draft waited about 37 min. Together about 3.9 h.
- Cost at API prices (`tools/usage.py`, this agent only): $42.45, shortly before the final message. No paid service was used.
