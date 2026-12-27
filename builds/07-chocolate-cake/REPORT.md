# Report: 07 Chocolate cake

Result: `final/chocolate-cake.mp4`. H.264 CRF 16, 1280x720, 30 frames per second, 480 frames, 16.000 s, AAC stereo, 40 MB.

## Render
- Program: Blender 5.3, only with `-b`. Cycles with OptiX. GPU: NVIDIA GeForce RTX 3050 Laptop GPU (4 GB), driver 610.91.
- Settings: noise threshold 0.02, 96 samples maximum, OpenImageDenoise, AgX, motion blur, depth of field, persistent data.
- Camera: 100 mm, true f/2.8, film width 24.9 mm (Super 35), focus moves, small hand movement. No blur was added after the render.
- Estimate, written before the full render (3 frames of each shot): 5,676 s = 1.58 hours. Limit: 3 hours.
- Measured sum of the frame times: 5,605 s = 1.56 hours, mean 11.7 s. 3 blocks, 38 minutes maximum each. Clock time 11:20 to 14:41; two other builds used the lock between the blocks.

| Shot | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Estimate, s per frame | 14.4 | 8.3 | 10.7 | 13.4 | 12.2 |
| Measured, s per frame | 15.5 | 8.5 | 11.3 | 9.5 | 13.1 |

- GPU memory, all programs of the PC together, 1,073 readings with `nvidia-smi`: median 2,031 MiB, 95 % below 2,823 MiB, maximum 3,447 MiB. The memory of this render alone was not measured. So the limit of 3.2 GB for each shot is not proved. No render failed because of memory. The `mem` value in the render log (124 to 148 MB) is not a GPU peak; do not use it.
- 1920x1080 was not timed. Scaled by the number of pixels it needs about 3.6 hours, more than the limit.
- The final PNG frames were in `frames/`: 480 files, 544 MB. They were deleted after the check. They had no grade; `post.sh` and `join.sh` add it.

## Tests
| Test | Result |
|---|---|
| ffprobe: 480 frames, 16.000 s video, 16.000 s audio, 1280x720 | passed |
| Pop test on the PNG frames and on the MP4 (`jump.py`): jumps outside the 4 cuts | 0 found |
| Black frames | 0 found |
| One frame per second of the MP4, looked at | passed (`final/film-1-per-second.jpg`) |
| Draft 480x270, each second frame | no pops; 4 corrections came from it (`NOTES.md`) |
| Ridges of shot 2 become flat (simulation data) | mean size 0.25 mm to 0.06 mm in 2.4 s |
| Drop of shot 1 separates | frame 71 (2.4 s) |
| Sound | -18.3 LUFS. Checked with numbers only. Nobody has listened to it |

## Compare rounds
4 written rounds for each shot with three differences each, then 1 round for the colour grade only (`NOTES.md`). Shot 2 and shot 4 were both compared with 07-b, because 07-b shows parts of both.
No sub-agents: `BRIEF.md` forbids them. One agent made all parts and also did the critic step. So no independent critic has looked at the pictures.

## What is still worse than the references
The creator of the reference wrote that real-world videos and an AI video tool were used with Blender. This version is code only. The largest differences are the hand and the fluid.

**07-a, drips (shot 1).** (1) Our drips have almost the same width and equal round arches; the reference drips are more irregular. (2) Our nuts look like small polished stones in some places; the reference nuts are soft lumps below the glaze. (3) Our sponge has flat oval holes and horizontal streaks, almost like stone; the reference is moist and creamy. (4) Our rack wires are brighter, and the reference background is darker.

**07-b, wide shot and hand (shots 2 and 4).** (1) The reference glaze has thick folds, webs and many drips over drips; ours is one smooth layer. (2) The hand in shot 2 has a correct general shape, but the skin has little detail and the fingers do not move against each other. In shot 4 only the finger ends are visible, and the resting fist is a simple block shape. (3) The shirt and the apron have few folds. (4) The spatula in shot 4 only moves away; it does no work.

**07-c, side view (shot 3).** (1) The reference shows drops that run down on top of older drips and stain the sponge; ours has no stains. (2) The reference has short, very bright window highlights on the arches; ours are wider and softer. (3) Our nuts are too clear and too much on the surface.

**07-d, meringue (shot 5).** (1) Our peaks have a flat vertical edge at the base; the reference peaks are round there. (2) The reference cone shows the open mouth with a broken edge; ours is cut by the picture edge and is more orange. (3) Our chocolate ball is very round and even. (4) The hand on the bag is only a blurred shape at the top edge.

## Physical and not physical
- FLIP: one test with Mantaflow and viscosity (2,993 s, 6 of 12 CPU threads). It made one wide tongue without drips (`final/flip-test.jpg`). It is not in the film.
- Drips: a growing thickness field, not a simulation. The speed and the end of each drip are chosen by hand. The prompt permits modelled drips if the simulation gives no clean drips.
- Top of shot 2: a real thin-film simulation (gravity, surface tension, viscosity 30 Pa s, spatula edge).
- The nuts on the top do not move when the spatula goes through them.
- The falling drops of shot 4 fall 3 times slower than real (slow motion). The puddles grow by a formula.

## Open points that I decided
- 1280x720, the size of the references.
- Sound: the prompt orders none. A quiet synthesized track was added (`sound.py`). To remove it: `ffmpeg -i chocolate-cake.mp4 -an -c:v copy out.mp4`.
- No downloads, no HDRI, no textures.
- "One large soft window": there is one window light, plus two large weaker lights as bounce and one dark card. Shot 5 and shot 2 have no left bounce.
- The grey-box sheet (`final/greybox.jpg`) was made after the first colour stills, not before them.

## Not done
- No Colab notebook: the local time is below 8 hours, and the task forbids Colab.
- No 1920x1080 version.
- No turntable of the glaze alone. The other turntables (`final/turntable-*.jpg`) show the assets before the last corrections; the peaks and the spatula neck changed after them.
- `make_all.sh` was not run from start to end. Each of its steps was run alone.

## External code, tools, data and published formulas
| Item | Author | Use |
|---|---|---|
| Blender 5.3 with Cycles | Blender Foundation and contributors | models, render |
| Mantaflow (in Blender) | N. Thuerey, T. Pfaff and contributors | FLIP test only |
| OpenVDB (in Blender) | K. Museth, DreamWorks Animation, Academy Software Foundation | mesh of hand, arm, shirt, apron |
| OptiX | NVIDIA | ray tracing |
| OpenImageDenoise | Intel | noise removal |
| AgX view | T. Sobotka; Blender version by the Blender project | colour view |
| Gradient noise | K. Perlin, 1985 and 2002 | surface detail |
| Cellular noise | S. Worley, 1996 | air holes, bubbles |
| Polynomial smooth maximum | I. Quilez | arches between the drips, joints of the hand |
| Lubrication (thin-film) equation | O. Reynolds, 1886; thin-film form from the general literature | simulation of shot 2 |
| NumPy, SciPy (FFT), Pillow | their open-source projects | calculation, sheets |
| FFmpeg, x264 | FFmpeg project, VideoLAN | film file, grade |
| `kit.py`, `render.py`, `film.sh`, `join.sh`, `jump.py`, `sheet.py`, parts of `sound.py` | build 14 of this project | reused and changed |

The authors in this table come from general knowledge. They were not checked on the web.

## Time and cost
Start to report: 5 h 13 min, of which 3 h 21 min are the full render with its waits. Cost from `tools/usage.py` with `agent-ashow07`: TOTAL $33.52. Paid services: none.
