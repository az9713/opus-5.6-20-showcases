# 15 - A walk through art history (Godot 4.7.2)

A walker follows a golden dog on one path by the sea to a white house. At each of five gates the complete world changes its style.
The styles are pointillism, woodblock print, tenebrism, art deco, op art and Dada collage.

## Start
- Double-click `start.cmd`. It starts the installed Godot 4.7.2 with the project in `godot/`.
- The start screen and the pause menu show the keys: W, S, A, D or arrows, Shift, mouse, F (call the dog), C (automatic walk), 1 to 6 (go to a style), H, N, Q, F11, Esc or M.
- Esc frees the mouse.

## Result files
| File | Content |
|---|---|
| `film/art_history_walk.mp4` | recorded walk with music: 172.2 s, 5,165 frames, 1920x1080, 30 frames per second, H.264 CRF 16, AAC, 1,006 MB |
| `final/compare_a_point.jpg`, `compare_b_wood.jpg`, `compare_c_op.jpg`, `compare_d_deco.jpg` | reference frame above, my picture below |
| `final/six_styles.jpg`, `final/<style>_1.jpg` | the same camera position in the six styles |
| `shots/marks_60_frames_each_style.mp4` | 360 frames, 60 for each style: test of the fixed marks |
| `film/art_history_walk_720p.mp4` | the same film, 1280x720, smaller file |
| `shots/film_one_frame_per_second.jpg` | one frame for each second of the film |
| `shots/gate/sheet.jpg` | look back through the gates, path to the house |
| `NOTES.md` | the three largest faults of each style in each round |

## How the picture is made
- The project draws with the RenderingDevice of Godot (Vulkan) and its own GLSL shaders. It does not use Godot scene nodes for the 3D world. A `Texture2DRD` shows the picture. The start screen, titles, captions and music use normal Godot nodes.
- Each world draws a buffer with colour and a semantic number for each object (32 types), and a buffer with normal, random number and distance. The painter pass of each style reads these buffers.
- Pointillism and tenebrism: about 2 million possible brush points are fixed on the surfaces. The program draws about 150,000 to 185,000 of them in each picture.
- The other four styles draw lines, stripes, paper and flat shade from positions on the surface. The outlines come from the semantic numbers and the distance.
- Each style also changes geometry: for example a different mountain, pine, bushes, figures, liner, spheres, cut paper.
- Gate: both worlds are drawn, and a stencil test puts the next world into the opening. The world changes when the walker goes through the gate plane. The gate behind the next gate shows a simple painted board with four colours, not a third world. Its picture changes slowly to the real world from 0.3 to 3.2 m after the change.
- Dog: one skin around 14 bones. It walks, runs, waits, sits, and looks at the walker. The style of the dog changes with the world.
- Music: six loops of 45.7 to 77.1 s and a sea sound. `tools/music.py` calculates them from formulas (no samples).

## Frame rate
GPU string from Godot: `NVIDIA GeForce RTX 3050 Laptop GPU`. Picture size: 1920x1080, high quality, no vertical sync, GPU lock held.
150 frames for each position while the walker moves. The table gives frames per second, then (mean time / time that 95 % of the frames stay below).

| Style | start of the world | middle | 4 m before the gate, two worlds drawn |
|---|---|---|---|
| Pointillism | 160 (6.3 / 31.9 ms) | 219 (4.6 / 5.1 ms) | 92 (10.9 / 11.9 ms) |
| Woodblock Print | 108 (9.2 / 10.2 ms) | 106 (9.4 / 10.9 ms) | 78 (12.8 / 13.8 ms) |
| Tenebrism | 133 (7.5 / 8.5 ms) | 127 (7.9 / 8.9 ms) | 79 (12.6 / 13.9 ms) |
| Art Deco | 117 (8.6 / 9.6 ms) | 117 (8.6 / 9.4 ms) | 114 (8.8 / 9.8 ms) |
| Op Art | 264 (3.8 / 4.4 ms) | 205 (4.9 / 5.8 ms) | 62 (16.2 / 17.5 ms) |
| Dada | 71 (14.1 / 14.8 ms) | 70 (14.3 / 15.3 ms) | no gate |

The target was 45 frames per second. The lowest mean is 62 (op art at the gate). In the pointillism start position more than 5 % of the first frames after loading needed about 32 ms.

Load time: 1.1 to 4.3 s. Texture memory: 403 MiB. Film render: 5,165 frames in about 5 minutes.

## Tests
| Test | Result |
|---|---|
| Play test with simulated keys and mouse (`shots/play.txt`) | 28 checks passed, 0 failed (1280x720, hidden desktop) |
| Complete walk through 5 gates to the house (in the play test) | passed; the dog was never more than 5.1 m away |
| Shader errors | 0 |
| Marks fixed to the surfaces, 60 frames for each style | passed, see the table |
| Music loops | 6 loops, no invalid value, largest step at the join 0.008 |
| Film check with ffprobe | passed: 5,165 frames, 172.17 s, 1920x1080, sound 172.17 s. No jump at the gates: the largest change of one frame is 5.3 times the median near it, and that frame has a change of only 0.9 of 255 |
| Command line of `start.cmd` | the same Godot program and the same `--path` argument started on a hidden desktop and showed the start screen. I did not run `start.cmd` itself. |

Marks test: the previous frame is moved with the camera and the depth buffer and compared with the new frame. The number is the mean colour difference (0 to 255). A low ratio means that the marks move with the surface.

| Style | moved with the surface | not moved | ratio |
|---|---|---|---|
| Pointillism | 13.9 | 37.2 | 0.38 |
| Woodblock print | 3.8 | 22.6 | 0.17 |
| Tenebrism | 6.3 | 15.4 | 0.41 |
| Art deco | 1.9 | 14.8 | 0.13 |
| Op art | 5.5 | 70.9 | 0.08 |
| Dada | 5.1 | 36.8 | 0.14 |

The two brush styles have the highest ratios. Their brush marks have a fixed place, but their size on the screen stays almost constant, so marks appear and disappear when the camera comes near.

## Rounds
- Grey world first, with a walk through it.
- Then six picture rounds for each style from the same three camera positions (4, 15 and 30 m after the gate). The pictures are in `shots/r1` to `shots/r6`.
- The prompt asks for separate painter and critic agents. BRIEF.md forbids sub-agents. I did both roles myself and wrote the faults in NOTES.md before I corrected them. A second person did not check the pictures.

## What is still worse than the reference frames
**15-a, pointillism**
- The reference has much smaller dabs at a distance and visible white canvas between them. My dabs are larger and more equal in size.
- The figures in the reference have a clear shape with dress and parasol. My figures have a waist, a wide skirt and a parasol, but the head and the arms are not clear.
- The reference has large pink clouds with a clear shape. My clouds are weaker.

**15-b, woodblock print**
- The bushes in the reference have scalloped leaf clouds in three greens. My bushes are round balls with few leaf lines.
- The reference has rocks, reeds and thin grass at the water. I have fewer objects and thicker grass.
- The town in the reference has smaller houses with more detail. The snow edge has more teeth.

**15-c, op art**
- The reference has a mountain with long ridges in different directions. My ridges are zigzag lines with almost the same width.
- My ground lines are thinner, so the middle distance looks grey at a small picture size.
- The sea in the reference has rings and waves. My sea has straight lines.

**15-d, art deco**
- The fans in the reference are larger and nearer and have more parts. The ship is nearer and larger.
- The bushes in the reference have leaf edges. My bushes are smooth shapes with two tones.
- The dog in the reference has a softer body. My dog has hard shade edges.

**No reference frame**
- Tenebrism: the windows of the house are not clear at more than 40 m. The next gate is the brightest object in the picture.
- Dada: half-tone areas look blurred at a distance. Some map text on the hill is mirrored. The dog has a low contrast on the newspaper path.

My pictures do not match the reference frames. They use the same principles and a similar view.

## Open choices
- The art deco world uses fans, a liner with an anchor sign, and a sun with rays, as reference frame 15-d does. The shapes are my own code. Tell me if you want different objects.
- When the frame rate is less than 44 for 2.5 s, the program lowers the picture resolution in steps of 12 % to a minimum of 60 %. When the rate is more than 64, it raises the resolution again. Key Q sets a low or high maximum. The normal program has a limit of 72 frames per second to keep the laptop cooler.
- The project needs the installed Godot. An exported program needs the export templates, and a download was not permitted.

## Not done
- The three.js version was not continued, as ordered.
- No real walk by a person with keyboard and mouse. The play test uses simulated input.
- No sound check by ear. I checked only numbers of the music.
- `start.cmd` itself was not run (see Tests).
- No test on a different graphics card.

## Time and cost
- Clock time: 05:43 to 09:44 on 2026-12-26 (4 h 1 min). In this time are approximately 1.1 h of waiting for the GPU lock. From 08:27 to 09:39 commands of a few minutes needed 72 minutes; the laptop was probably in sleep mode.
- Cost: $32.78 at list prices (text of `tools/usage.py` at 09:44).

## External code, tools and published formulas
| Item | Author | Use |
|---|---|---|
| Godot Engine 4.7.2 (MIT licence) | Juan Linietsky, Ariel Manzur and the Godot contributors | engine |
| FXAA (idea of the edge filter) | Timothy Lottes, NVIDIA | edge smoothing in the composite pass |
| "Hash without Sine" formulas | Dave Hoskins | random numbers in the shaders |
| Distance to a round cone, smooth minimum | Inigo Quilez | shape of the dog |
| Surface nets | Sarah Gibson | mesh of the dog |
| Octahedral normal encoding | Quirin Meyer and co-authors | normal buffer |
| Value noise and fractal sum | Ken Perlin (origin of the method) | ground, clouds, paper |
| NumPy | NumPy developers | music calculation |
| Pillow | Jeffrey A. Clark and contributors | contact sheets |
| FFmpeg with libx264, AAC and libvorbis | FFmpeg, VideoLAN and Xiph.Org developers | film and music files |
| Windows system fonts (Georgia, Arial, Impact, Century Gothic, Segoe Print, Palatino Linotype, Courier New, Bahnschrift, Times New Roman) | Microsoft and Monotype | titles and captions; the titles and the Dada letters are stored as pictures in `godot/baked/` |

The unfinished three.js version in `src/` stays in the folder. The Godot project does not use it.
