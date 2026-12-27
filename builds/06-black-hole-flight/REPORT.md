# Showcase 06: flight into a black hole

Result: `index.html` (one file, 852 KB, no network). Double-click it. The first start took up to 25 s (the GPU driver builds the shaders). A later start in the same browser took 2 to 3 s.

## Measured
- GPU string: `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- Frame rate at 1920x1080, full resolution, high quality, no vsync, one pixel read back in each frame, 140 frames for each place, GPU lock held:

| View | fps | mean ms | p95 ms |
|---|---|---|---|
| shot a (orbit) | 85.1 | 11.8 | 13.1 |
| shot b (low flight) | 59.4 | 16.8 | 17.9 |
| shot c (disk) | 83.9 | 11.9 | 12.9 |
| shot d (inside) | 90.5 | 11.1 | 12.2 |
| Last Light | 69.1 | 14.5 | 16.0 |
| Frozen Lake | 75.9 | 13.2 | 16.4 |
| Cinder Coast | 85.6 | 11.7 | 12.8 |
| Stone Arches | 58.7 | 17.0 | 18.1 |
| Long Canyon | 70.6 | 14.2 | 15.1 |
| Storm Deck | 94.6 | 10.6 | 11.3 |
| low orbit, sky only | 132.3 | 7.6 | 8.7 |
| above the disk, r = 7 | 105.6 | 9.5 | 10.6 |
| r = 2.4 | 96.2 | 10.4 | 11.4 |

The target was 50 fps. The lowest value is 58.7 fps. These are still cameras. Fast flight makes up to 4 new ground tiles in each frame; its frame rate was not measured. The automatic resolution scale was seen at work one time (1766x994 in an early, slower version).

- Compare rounds: 8 (`NOTES.md`). Pictures: `final/compare-a.jpg` to `compare-d.jpg` (reference on top), `compare-all.jpg`, `flight.jpg`.

## Tests
- `node tools/phys.mjs`: 0 failed. Shadow edge b = 2.598 at five radii, weak bending, table angles, fall time, clocks, 0.6567 s from horizon to centre, tide.
- `node tools/play.mjs`: 39 checks, all passed. It uses simulated keys and mouse: start, W S A Right Q E Shift X C H L, Esc, M, menu buttons, one sound slider, autopilot to all 9 places, one full orbit with engines off (149 to 150 km in 376 degrees), fall to the end text, Enter, heat damage, engine loss, sound level, the full tour (canyon, coast, orbit, disk, hole, end). No console error.
- Height of the ground in JavaScript against the GPU: 41 tiles, largest difference 0.06 m.
- Table against RK4 for shot a: left and right shadow edge on one picture line differ by 0 and 1 pixel. The gas texture is not the same (mean difference 5 to 11 of 255), because the two ways take their gas samples at different places.
- Not tested: a person at the keys, the sound by ear, the arrow keys except Right, and the sliders for all and space.

## Physics note
- **Exact (Schwarzschild metric, solved with numbers):** light paths (RK4 with adaptive steps, or the table when the camera is near Nox), shadow size, photon ring place, lensed disk and stars, aberration for a moving camera, frequency shift of the disk (Doppler and gravity together), Kepler speed of the gas, your clock and the far clock, free fall, 0.6567 s from horizon to centre for 100,000 suns.
- **Approximate:** flight with engines near the hole, gas thickness, two crossings of the disk in the table path, brightness of the gas (exponent 2.4 on the shift, not 4), inside 3 radii the gas keeps the shift of r = 3.15, tide on the ship as a simple load.
- **Invented:** engines, the photon ring line (drawn brighter than real), gas noise, brightness changes with camera distance, slow motion (up to 35 times), Nox itself. Nox is at 20 horizon radii. The tide would tear it apart. Its picture is not bent by the hole, and the game treats it as at rest.

## What is still worse than the reference
**a:** The front of the disk is brighter and coarser; the reference has fine dark-brown threads. The lava has many thin red lines; the reference has fewer, thicker orange rivers and more dark rock. Cloud spirals are thick rolls, not fine streaks. The blue limb is wide and soft, not a thin line. The ship is small behind its engine light.

**b:** The ship shows its underside with strong light and dark squares; the reference ship is dark, smooth and seen more from the front. The lower image of the disk behind the horizon is nearly hidden. The ground looks like lumps, without the haze layers and far mountains. The gold light on the water below the ship is weak. The clouds at the right are too light.

**c:** The gas is too even and too bright; the reference has black gaps, sharper streaks and more depth. The hole is larger in the picture. There is no white haze on the right. The Nox marker is not in the picture.

**d:** The reference has a pinch with a white bridge at the top; this build has a plain ring. The sides are whiter than the gold-brown reference. The engine beams are short; the reference has three long beams. The ship lost its wing plates in large pieces (62 parts), so its shape is weaker than in the reference.

**Other faults:** storm clouds show vertical columns close up, and dotted edges. The gas shows a fine net pattern in some still pictures. Steep rock has stretched texture. Arches have no collision: you can fly through the stone.

## Open choices that I made
- The hole has 100,000 suns, no spin and no inner horizon. The reference text shows an "inner horizon" label; this build shows "Centre".
- Nox has a radius of 200 km and a gravity of 8 m/s2.
- The ship has 313 parts (the task said about 250).
- Boost has no limit. The engines go off at 3.4 radii when the autopilot flies to the hole.
- `node_modules` is a copy from build 18. It is necessary only for `node build.mjs`.

## Not done
- No heat haze in the reflections, no shadow of the ship on the ground, no rain.
- No measurement of the frame rate in fast flight or at low quality.

## Time and cost
102 minutes to this report. API-equivalent cost at that time: $16.55 (`python ../../tools/usage.py $(cat .start) ashow06`). The text SHOWCASE-06-BLACKHOLE gave $0.00, because the tool looks for the text in the file path and not in the prompt; `ashow06` is in the path of this transcript.

## Before a publication
These short texts are the same as in the reference pictures: "Last Light", "One radius out", "Storm deck", "Frame cracked", "Nox falls behind. The hole does not". The planet name "Nox" comes from the prompt. Replace them in `src/hud.js`, `src/flight.js` and `src/main.js` before you publish the game.
