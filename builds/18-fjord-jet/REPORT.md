# Fjord jet: report

Scene: `index.html` (one file, 685829 bytes, no network). Final pictures: `final/a.png` to `final/d.png`, 1920x1080, scale 1.0.
Compare rounds: 3 full rounds. Notes: `NOTES.md`. Pictures of each step: `shots/w0` (before round 1) to `shots/w3` (after round 3), `shots/w4` (final).
After round 3, only faults were corrected: grain on calm water, a flat start of the wake, too many snow spots.

## GPU string
`ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`

## Frame rate
Conditions: 1920x1080, scale fixed at 1.0, high quality, hidden Chrome without the refresh limit, GPU at 0% before the start, mains or battery power not recorded.
One pixel is read back in each frame, so the GPU must finish the frame. Each value is an average over 2.5 to 3.5 s.

| Part | Frames per second | 99% frame time (ms) |
|---|---|---|
| shot a | 68.6 | 17.8 |
| shot b | 64.2 | 22.8 |
| shot c | 71.0 | 19.0 |
| shot d | 58.0 | 21.5 |
| intro (desk and fjord together) | 60.6 | 23.2 |
| automatic flight, 4 places | 63.6 to 78.0 | 17.0 to 23.3 |
| low quality (L key) | 117.8 | 15.3 |

All averages are above 50. The 99% frame time is above 20 ms in some parts, so single frames are slower than 50 fps.
After this measurement, one number in the snow colour changed. The frame rate was not measured again.
Not measured: a visible window, and the automatic resolution scale below 1.0 (it never had to go down). The load time in the test browser was 3.2 to 5.5 s.

## Choices that the prompt left open
- "At the end": the flight ends after 3 photos, or at the end of the automatic route. Then the view goes back out of the lens to the desk with the three prints. Enter starts again.
- The automatic flight takes its own 3 photos, so the desk is never empty.
- W or up arrow climbs, S or down arrow dives. After 30 s without input, the automatic flight starts again. F starts it immediately.

- Menu, added after the first version because the project owner could not find the keys: the "Menu (M)" button at the top right, the M key or the Esc key stops the flight and shows all keys. `node tools/menu.mjs` tests it (11 checks, all passed in hidden Chrome). The pictures in `final/` and the frame rates are from before this change.

## What is still worse than the reference
No frame is a match. The composition and the colours are near; the surfaces of the jet and the calm water are not.

- **a:** The rock has smooth, wide columns; the reference has rougher rock and stronger black vertical stripes. The jet is more even in colour; the reference has broad shine and white light on the lower side. The trails are single straight lines; the reference has several thin curved strands. The trees are more even in size.
- **b:** The jet is paler and more violet; the reference has dark blue paint. The arch top is a row of teeth, and the bridge above the hole is thinner. The left wing-tip trail is almost invisible. The moss is small spots; the reference has long green bands. The engine discs are too white in the middle.
- **c:** The trees are darker, and the grass and the stones on the shore are not clear. The jet body is pale violet, and the tail fins lean back more. The wing has regular white stripes; the reference has fine curved air streaks. The gold area on the water covers more of the picture and has grain. The tree line in the mirror image is not visible.
- **d:** This frame has the largest difference. The mirror image of the jet is broken into patches; the reference has a clear outline and a visible fin. The white and blue areas on the body are straight polygons; the reference has a curved white band. The body is flatter. The wake is grey-white and short; the reference has long turquoise waves and a high plume of drops. The far fin is too light. The shore has no clear stones.
- **All frames:** The background blur shows fine horizontal lines on trees.

## Fixed state
The random seeds are fixed. The sound noise uses `Math.random`. A pixel comparison of two runs was not made.

## Tests with simulated input (final build)
All checks passed, with 0 console errors: `node tools/play.mjs story` and `node tools/play.mjs fly`.
- Desk, flight into the lens, automatic flight with 6 cameras, 3 photos, desk with 3 prints, Enter starts again.
- W, S, A, right arrow, Shift, C (6 cameras), P (3 photos end the flight), F, L.
- Soft collision: 6 start points with a dive and different directions. The jet centre stayed at least 1.3 m from ground, rock and water in every run.

- Full automatic flight with no input, 1920x1080, final build (`tools/full.mjs`): 61 s from the desk to the desk, 3 photos, 0 errors. The jet centre stayed at least 2.35 m from ground, rock and water, and the camera at least 3.75 m. The automatic scale stayed at 1.0.

Limits of these tests:
- `play.mjs story` moves the jet along the route in steps. The full flight is a different test, `node tools/full.mjs`.
- The collision test checks the centre of the jet. A wing (6 m) can go into rock. Trees have no collision.
- Sound: the signal level is above 0. No person listened to it.
- D, the up, down and left arrows use the same code as the tested keys, but they were not pressed.
- The start after 30 s without input was not tested.
