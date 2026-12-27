# One oak, 100 years: report

Film: `oak-100-years.mp4` (1920x1080, 30 frames per second, 1,200 frames, 40.0 s, H.264 CRF 16, AAC sound, 205 MB).
Sound: `soundtrack.wav` (made by `tools/sound.mjs`). Scene: `index.html?play` plays it live in Chrome (needs a GPU; first picture after about 10 s).
Final pictures: `final/a.png` to `final/d.png`, and `final/*_compare.jpg` (reference above, film below). Shot list and compare log: `NOTES.md`.
Compare rounds: 6, and two drafts of the full film at 640x360. No frame is equal to the reference.

## Render
- GPU string (WebGL UNMASKED_RENDERER): `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- Time test before the full render: 6 groups of 10 frames at 1920x1080 with 48 samples took 0.99, 1.09, 2.89, 1.15, 0.72 and 1.63 s for each frame. Calculated: 1,200 x 1.40 s (average by shot length) = about 28 minutes. Measured: 1,536 s = 25.6 minutes (1.28 s for each frame).
- 48 jittered samples for each frame (the prompt asks for 16). Fast camera moves and macro shots have up to 84. The same samples give edge smoothing, motion blur, depth of field and soft shadows.
- The oak has 83,584 branch points. Leaves alive at year 30 / 50 / 70 / 85 / 100: 60,047 / 124,061 / 157,536 / 176,434 / 203,991.

## Tests
| Test | Result |
|---|---|
| `node tools/same.mjs`: the same second gives the same picture, again and after a jump | PASS, 0 values differ at 3, 10, 18.5, 24, 30 and 38 s (640x360). Two separate page loads also give identical files at 10, 24 and 38 s |
| Search for `Math.random` and clock calls in `src/` | PASS. The clock is used only for the build-time message and for `?play`. One variable pointed to `Math.random` but was not used; it was deleted after the render, and the new build gives the same file as the film frame at 24.4 s |
| `index.html?play` in headless Chrome, 1280x720 window, 20 s | 1,699 frames (85 callbacks per second, 1 sample for each frame; the GPU time was not measured separately), 0 errors |
| `python tools/pops.py frames` on the final frames | 24 frames have a jump above the limit. 14.90 to 15.03, 17.20 to 17.50 and 18.77 s: lightning, on purpose (largest value 93.3 of 255 at 17.20 s). 8.23, 31.8, 36.8 to 38.9 s: examined in frame strips, and the corners at 8.23 and 38.87 s at full size; they are fast camera moves and leaves near the camera. No pop found. Correction of 26 December: this is wrong. The broken branch disappears at 19.8 s, and the swing appears suddenly at 20.4 s.|
| ffprobe | 1,200 frames, 40.0 s picture, 40.0 s sound |
| Sound level | -15.2 LUFS, peak -0.9 dBFS, no bad sample |
| Contact sheet of the final film, one frame each second | examined, no missing part and no wrong season |

No person has listened to the sound. The sound was checked only with numbers.

## What is still worse than the reference
- **a (sprout, 7.7 s):** The soil lumps are smaller and flatter, and the front of the soil is darker. The moss looks like short grass; the reference has soft pads. The background is a near fir line; the reference has a wide, open meadow with small trees. The two first leaves are large and very regular.
- **b (storm, 16.6 s):** The crown is lighter, more regular and almost a closed ball; the reference crown is dark, with open parts and single hanging branches. The wind bends the crown less clearly in a still picture. The water between the grass is much less visible. The forest is higher and nearer, so less sky is visible. The rain is denser and more regular.
- **c (autumn, 30.2 s):** The crown is brown-orange and even; the reference has groups of yellow, orange and red leaves with a strong light edge. The flying leaves near the camera are fewer and smaller. The main limbs are hidden. The forest is one closed line; the reference has open groups.
- **d (snow, 34.6 s):** The limbs are too wavy and there are too many limbs of the same thickness; the reference has straight, clear limbs with fine twigs. The picture is brighter and more blue; the reference is mauve. The forest is a closed line and not open groups. Small grass tips are visible as dots on the snow.
- **All frames:** Grass, bark and leaves have a clear computer-graphics look. This is not equal to a nature film.
- **Other faults:** At 38.2 s a leaf group seems to float left of the trunk; it is on a 6 mm twig 4 m behind the trunk, and the lens blur hides the twig. The camera move from the tree to the moss (36.4 to 38.7 s) is fast. The scar of the broken branch is small and difficult to see after year 50. Tops of the crown are cut by the picture edge in the summer shot.

## Choices
- The film is one continuous camera path on one axis, without cuts. Only distance, height and tilt change.
- Resolution: the second option of the prompt (1920x1080 with samples), not 3840x2160.
- The film starts from black and goes to black at the end.
- The young tree has two autumns at years 6 to 9 and 11 to 15. The year number continues between them.
- The swing stays on the tree after year 50 and is also in the autumn and snow shots, as in the references.

## Not done
- No picture at 3840x2160.
- No listening test.

## Cost
About $15.48 API value, with 2 advisor calls in it. Work time: 87 minutes, with 25.6 minutes of render. The cost was read with `tools/usage.py` and the text `ashow12`: the tool searches the transcript path, and the text SHOWCASE-12-OAK is not in the path, so it gave $0.00. The value can be too low: it has only the calls that were in the local transcript when it was read. No paid service was used.
