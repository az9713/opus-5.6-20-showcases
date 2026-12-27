# 10 game graphics terms: report

Film: `game-terms.mp4` (1920x1080, 30 frames each second, 5,400 frames, 180.0 s, H.264 CRF 16, AAC sound 48 kHz, 288 MB).
Sound: `soundtrack.wav`, made by `tools/sound.py`. Scene: `index.html?play` plays the film live in Chrome without sound and with 1 sample for each frame (needs a GPU; the first picture comes after about 15 s).
Comparison pictures: `final/`. Shot list, grey-box contact sheet and compare log: `NOTES.md`.
Compare rounds: 8. No frame is equal to the reference.

## Render
- GPU string: `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- Size: 1920x1080, 32 jittered samples for each frame (the prompt asks for 16 or more). The same samples give edge smoothing, motion blur and depth of field. This is the second of the two methods that the prompt permits; there is no 3840x2160 picture.
- Estimate, written before the render started (10 frames at 1920x1080 with 32 samples, with the GPU lock): 0.84 s for a frame of the fight and 0.19 s for a frame of the stop. 1,680 x 0.84 s + 3,720 x 0.19 s = 2,107 s = 35 minutes. Limit: 3 hours.
- While time stands still, the scene, the camera and the clouds do not move. Each side of the slider is rendered one time and is used for all frames of that stop.
- Measured: 42.2 minutes for 5,400 frames (469 ms for each frame on average), 1.2 times the estimate. Block 1: 38.0 minutes, 5,129 frames. Block 2: 4.2 minutes, 271 frames. The lock was free for at least 130 s between the blocks.
- The PNG frames are in `frames/` (5,400 files, 21 GB). They stay there until the main session has checked the film. Then the folder can be deleted.
- To render again: `sh final.sh`. It continues at the next missing frame.

## Tests
| Test | Result |
|---|---|
| `tools/numbers.mjs`: each number in a caption against the scene data; the two sides of each slider are different | PASS, 21 of 21. The test does not cover the size of the fog picture: "448 fog tests per pixel" is true for the 960x540 fog picture, not for each pixel of the film. |
| `tools/same.mjs`: same time gives the same picture (10 times, drawn again and after a jump) | PASS with a small limit: at most 32 color values of a picture differ, by at most 4 of 255 |
| ffprobe on `game-terms.mp4` | 5,400 frames, 180.000 s, 1920x1080, yuv420p, 30/1; sound 180.000 s |
| `tools/pops.py` on the final frames | 24 large changes. All are at cuts, impacts or switch steps of the last shot |
| One frame for each second of the final film, as one contact sheet | All 10 terms, labels, sliders and the end are there; no empty frame |
| `tools/sound.py` | 94 events, none without a clear start; no clipped value; level -20.6 dB rms, peak -1.4 dB |
| ffmpeg loudness of the sound in `game-terms.mp4` | -18.7 LUFS, true peak -0.3 dBTP |
| `tools/simcheck.mjs`, `tools/geotest.mjs` | Print values only, no pass limit: the cloth positions are finite, 0 bad vertex values |
| `index.html?play` in headless Chrome, 15 s | 0 errors. The frame rate was not measured |

Mean difference between the two sides of each slider, from 0 to 255 (part of the picture without labels): fog 64.7, occlusion 2.7, depth of field 7.7, mesh 116.4, rig 42.6, textures 46.1, particles 2.5, hit shapes 52.6, cloth 2.5, grade 12.1. The values for particles and cloth are small because these change only a part of the picture. The value for occlusion is small because the effect is weak (see below).

## What is still worse than the reference
General
- Ambient occlusion is the weakest lesson. The difference is 2.7 of 255, and at normal film size it is hard to see. In shot 2 look at the folds of the robe and at the ground below the stones.
- Most fight pictures use a similar wide view of the same place. The reference changes the view and the place of the boss more.

a (19.6 s, volumetric fog)
- The fog is grey-violet. The reference fog is warm olive-yellow near the fire.
- The boss is on the fog side, not in the dark side as a black shape. The water shows less reflection.
- The ground has less detail: no wet mud, fewer branches near the camera.

b (77.0 s, skeletal rig)
- The boss stands more upright, and its face looks at the camera. The reference boss bends far down over the knight, with much larger hands.
- The flames are larger and whiter, and the picture is brighter and more red. The reference is darker, with more contrast.
- The bark and the ground show less small detail.
- At this time our picture already shows the slider. The reference frame does not.

c (93.1 s, textures)
- The mask is a flat oval with a small nose and a straight mouth. The reference face has eyelids, eyebrows, a full nose and lips.
- The cracks are regular cells. The reference has finer cracks of many sizes.
- The hood is a simple shape with hair lines. The reference has layers of woven cloth with holes.

d (124.33 s, hitboxes)
- The boss is smaller in the picture and more upright. The reference boss bends forward.
- The cloth folds are softer. The ground has fewer stones and less mud.
- The cut mark on the robe is a plain bright line.

## Choices
- The film has an introduction of 8 s and an end of 12 s. The prompt gives only the 10 terms of 16 s each. The end shows the 10 techniques one after the other on the same picture.
- Three terms show data that is not in the normal picture: triangles, bones and hit shapes. For these three, "off" is the final picture and "on" is the overlay. For cloth, "off" is a stiff robe and cape that follow the bones.
- The slider goes from the left to the right for the techniques and from the right to the left for the three overlays.
- "Particles" in the caption counts embers, ash, flying leaves and sparks of the complete shot. Not all of them are visible at the same time.
- The name of the boss is "Ysolde, Mother of Tallow". It was invented for this film.
- The camera stands still during each stop, because it uses the fight clock. The reason is the render time: a moving camera needs a new picture of the scene for each of the 3,720 frames of the stops.
- The triangle number of shot 4 (390,190) is the sum of the body, the strips of cloth and hair, and the robe of the boss.
- The term names are given by the prompt. The counter ("Term 1 of 10") has the same words as the reference. The sentences and the number lines are our own text.
- The bar at the bottom of the fight pictures is drawn. The health value comes from the time, not from the hits.

## External code, tools and published formulas
No model, picture, font file, sound or sample was downloaded. The texts use the Windows font Segoe UI, which is not in the files of this project.

| Item | Author | Where |
|---|---|---|
| three.js r188 (MIT licence, text at the top of `index.html`) | three.js authors | renderer |
| esbuild 0.28 | Evan Wallace | `build.mjs` |
| Playwright, Chrome | Microsoft, Google | `tools/*.mjs` |
| ffmpeg, x264 | FFmpeg and VideoLAN authors | film file |
| NumPy, Pillow | their authors | sound, checks, contact sheets |
| Tone curve fit of ACES (matrices and curve) | Stephen Hill | `src/post.js` |
| Interleaved gradient noise | Jorge Jimenez | `src/glsl.js` |
| Hash functions with the constant .1031 | Dave Hoskins | `src/glsl.js`, `src/post.js` |
| Random numbers "mulberry32" | Tommy Ettinger | `src/util.js` |
| GGX light reflection | Walter, Marschner, Li, Torrance | `src/main.js` |
| Fresnel formula | Christophe Schlick | `src/main.js` |
| Phase function of fog | Henyey, Greenstein | `src/main.js` |
| Sample points | John Halton | `src/main.js` |
| Points on the lens disc (golden angle) | Helmut Vogel | `src/main.js` |
| Tangent frame from screen derivatives | Christian Schueler | `src/glsl.js` |
| Cells and cell borders | Steven Worley, Inigo Quilez | `src/bake.js` |
| Smooth minimum of distance fields | Inigo Quilez | `src/util.js`, `src/actors.js` |
| Surface nets | Sarah Gibson | `src/geo.js` |
| Cloth: position steps with distance limits | Thomas Jakobsen, Matthias Mueller and others | `src/sim.js` |
| Shortest distance between two line pieces | Christer Ericson | `src/util.js` |
| Gradient and value noise | Ken Perlin and others | `src/util.js`, `src/bake.js` |

The structure of the work (three.js, one page, `seek(t)`, PNG frames, checks) follows earlier builds. The work log shows files from `builds/12-oak-100-years` and `builds/20-pelican-film`. (Corrected on 26 December: an earlier text named 18 and 19.)

## Not done
- No render at 3840x2160 (32 samples at 1920x1080 are used instead).
- No person has listened to the sound or has watched the film in real time.
- The frame rate of the live page was not measured.

## Time and cost
- Time: 302 minutes from start to end, waits for the GPU lock included.
- Cost from `tools/usage.py`: $38.99 (value before the last message).
