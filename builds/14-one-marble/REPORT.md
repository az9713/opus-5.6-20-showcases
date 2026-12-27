# Report: 14 One marble

Result: `final/one-marble.mp4`. H.264 CRF 16, 1280x720, 30 frames per second, 1,260 frames, 42.000 s, AAC stereo, 82.0 MB.

## Render
- Program: Blender 5.3.0, only with `-b`. Cycles with OptiX. GPU: NVIDIA GeForce RTX 3050 Laptop GPU (4 GB).
- Settings: noise threshold 0.02, transmission 12, OpenImageDenoise, AgX, motion blur, depth of field, persistent data. Maximum samples: 40 (shots 1, 5), 48 (shots 6, 8), 56 (the other shots).
- Estimate, written before the start (3 frames of each shot): 9,624 s = 2.67 hours. Limit: 3 hours.
- Measured sum of the frame times: 9,487 s = 2.64 hours, mean 7.5 s per frame. 5 blocks, 38 minutes maximum each. The GPU lock was free for 130 s or more between blocks. Clock time: 05:05 to 08:16.

| Shot | 1 | 2 | 3 | 4 | 5 | 6 | 7a | 7b | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Mean s per frame in block 1 to 4 | 12.3 | 8.8 | 5.7 | 4.9 | 9.4 | 6.4 | 5.6 | 4.9 | 10.2 |
| Cycles memory (MB, "Mem" in the log) | 500 | 510 | 490 | 492 | 487 | 696 | 493 | 501 | 498 |

The largest memory use of all programs together was 2,417 MiB in the timing test. The limit of the prompt is 3.2 GB.

## Tests
| Test | Result |
|---|---|
| ffprobe: 1,260 frames, 42.000 s video, 42.000 s audio | passed |
| Pop test on the 1,260 final frames and on the MP4 (`jump.py`): jumps outside the 8 cuts | 0 found |
| Black frames | 0 found |
| Loop: mean change between the last and the first frame | 0.31 of 255 (PNG), 0.58 of 255 (MP4) |
| One frame per second of the final film, looked at | passed (`final/film-1-per-second.jpg`) |
| Draft 480x270, each second frame | 1 fault found (camera turned 90 degrees in frame 630), corrected |
| Sound | -15.3 LUFS. Checked with numbers and a spectrogram only. Nobody has listened to it |

## Compare rounds
4 written rounds for the full film (`NOTES.md`). Each shot had stills in 4 rounds or more. The three largest differences are written for each round, not for each shot. References exist only for shots 1/8, 3, 4 and 5. For shots 2, 6 and 7 there was no reference to compare.

## What is still worse than the references
**14-a, title.** (1) The letters are smaller and heavier; the reference letters are thinner, wider and look pressed into the paper. (2) The background marbles are flat, strong red and green; in the reference they show clear reflections and paler glass. (3) The light under the hero marble is a small white spot; the reference has a wide pink light. (4) The top of some background marbles is cut by the frame.

**14-b, dominoes.** (1) The reference camera is nearer and lower, so each piece has more depth. (2) The standing pieces in the reference are thin and evenly spaced lines; ours look paler and softer. (3) The reference has a second line of rainbow dominoes outside the disc; ours has a red gutter for the marble. (4) Our pattern has 8 equal petals and less detail.

**14-c, spectrum.** (1) The reference has a strong glow and a brighter floor; ours is darker, with harder lines. (2) The fallen dominoes around the stage are dark brown and yellow; the reference shows clear red and yellow. (3) The mirrors are small and dark; in the reference single mirrors catch light. (4) The marble is small in this shot.

**14-d, blades.** (1) The reference blades are clear glass with soft white reflections; ours look more like coloured plastic. (2) The reference has long smooth curves; ours has short stages with thin gold points. (3) Colours: ours uses only red, yellow, green and blue, as the prompt orders; the reference has the full spectrum.

## Other faults
- Shot 3: from about frame 322 to 485 the marble is very small at the edge of the disc, or outside the frame. It is not the hero there.
- Shot 6: the ink is made of small particles. Near its edges you can see grains, not smoke. At the end the ink hides most of the marble.
- Shot 7a: the yellow glass balls look like wood, because they refract the lines of the magnet field.
- Yellow is a pale or orange yellow in some shots, because AgX makes bright colours paler.
- Shot 7b: there is no marble in the first 3 to 4 frames.

## Physical and not physical
- Calculated: domino wave (0.94 m/s), speed on the rail, fall with air drag, pendulum lengths, first hit on the net, ink flow.
- Not physical: the net wave gets extra force after 34.62 s. The colours of the light web go around the ring by angle, not by true refraction. The rays are glowing cylinders.
- The caustic of the hero marble is a light map from our own ray trace, because Cycles made none through a sphere with objects inside. The background marbles use the Cycles shadow caustics.

## Open points that I decided
- 1280x720, the size of the references. The 9 test frames at 1920x1080 took about 2 times longer, which breaks the 3-hour limit.
- Font: Century Gothic Bold, already installed on this PC. No download. If this file goes public, check the font licence.
- The title text is word for word from the prompt, because the prompt orders it.
- Grade, bloom and light grain come from ffmpeg (`post.sh`) after the render.
- Step 7 has a cut at 34 s, so the film has 9 shot scripts. `s9.py` is step 7b.
- No textures, no HDRI, no Colab.

## Not done
- No 1920x1080 version.
- The rendered PNG frames and the ink cache are deleted (2.3 GB). `make_all.sh` makes them again: about 6 minutes of CPU time and 2.6 hours of GPU time. `make_all.sh` itself was not run from start to end; each of its steps was run alone.

## Time and cost
Start to report: about 5 hours, of which 3.2 hours are the render with its waits. Cost from `tools/usage.py ... ashow14` before this report: $31.55. Paid services: none.
