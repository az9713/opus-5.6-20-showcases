# Ocean splitter: report

Game: `index.html` (one file, 891,836 bytes after the Esc correction of 2026-12-25, no network). Final screenshots: `final/a.png` to `final/f.png`, 1920x1080, scale 1.0.
Compare rounds: 8 full rounds (the limit). Notes for each round: `NOTES.md`. Round screenshots: `shots/w1` to `shots/w8`.

## GPU string
`ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`

## Frame rate
Conditions: 1920x1080, final minified build, headless Chrome with `--use-angle=d3d11 --force_high_performance_gpu`, GPU at 0% before the start.
A Chrome start with no flags (headless and visible window) also gives the NVIDIA string.
A visible window at 1280x720 gave 135.0 fps in the split. A visible window at 1920x1080 was not measured. Battery power was not measured.
Values near 144 are probably a refresh limit, so the real value can be higher.

Fixed shot states, scale 1.0, high quality:

| Shot | Frames per second | 99% frame time (ms) | GPU time, median (ms) |
|---|---|---|---|
| a | 118.9 | 17.7 | 8.3 |
| b | 120.0 | 17.4 | 8.2 |
| c | 76.9 | 28.2 | 12.8 |
| d | 103.5 | 20.4 | 9.5 |
| e | 118.7 | 18.0 | 8.2 |
| f | 144.2 | 9.9 | 4.8 |

Live play with simulated input:

| Part | fps, scale fixed at 1.0 | fps, automatic scale | scale that the game selected |
|---|---|---|---|
| under water | 141.6 | 123.1 | 1.17 |
| split | 99.9 | 82.0 | 1.17 |
| run | 95.0 | 79.0 | 1.17 |
| tornado | 97.6 | 80.4 | 1.17 |
| low mode (L) | 122.2 | 144.4 | 0.70 |
| clap, sea closes | 119.0 | 110.3 | 1.14 |

All averages are above 50. Some single frames are slower than 20 ms (50 fps): the 99% frame time is 34.5 ms in "run" with automatic scale.
Not tested: the automatic scale never had to go below 1.0, because the GPU was fast enough.

## What is still worse than the reference
No frame is a match. The surfaces look more like a drawn game than the reference does.

- **a:** The foam on the far walls is vertical bands with hard edges; the reference has fine curling spray. The reference has a thick curl of foam at the right of the ring; mine has a smooth edge. The sun is hidden in haze. The sand behind the water shows hard, stepped ripple lines. The hands are less red and stand more inside the frame.
- **b:** The view shows a wide strip of sky; the reference shows mostly wall. The fingers are more bent. The whale is one smooth teal tone; the reference has a dark blue-grey back, a white belly and skin detail. The bubble has several broken highlights, not one curved highlight. The wall crest is a row of spikes. The mist at the wall foot is thicker. The chain looks new, and the bracelets are thinner.
- **c:** The tornado is paler, and its ribbons look like smooth plastic strips. The stones are rounded and smooth; the reference has rough cut blocks. The ship is too complete and clean. The walls have too many fine vertical streaks. The ribbons on the arms are too regular. The scene is lighter.
- **d:** This frame has the largest difference. The reference is dark and full of broken parts; mine is lighter and has a clean, almost complete ship. The suckers are too large and too far apart. The foam puffs are round and grey. The seabed has fewer chains, crates and corals. The fish school at the left is small.
- **e:** The camera looks along the canyon; the reference looks down from the crest. The wave shelf has soft blurred streaks; the reference has solid pale patches. The bright path is wider. The left wall has many white streaks; the reference is dark and calm. The rib arch looks thin.
- **f:** This frame is nearest to the reference. The surface has cyan patches, but no white sun patch. The light is greener. The stones are smooth. The forearms show thin white scratch lines that must look like water. The belly lines of the whale are too even.
- **All frames:** The veins on the hands are too strong, and the skin looks partly like wax. The bracelets are thinner than in the reference. The wall crest has a comb shape, and the bloom at the crest edges is weak. Whales inside the walls are faint.

## Fixed state
The random seed is fixed. Two runs of the six shots differ in at most 7 of 921,600 pixels per shot (threshold 2 of 255).

## Tests with simulated input (Playwright keys and mouse, final build)
All checks passed, with 0 console errors: `tools/play.mjs`, `tools/lean.mjs`.

- Open the sea: half width 2.4 m to 14.6 m while the left button is down.
- Release: width 13.88 m at 0 s and 13.77 m at 6 s; then the walls lean in (12.78 m at 24 s).
- Lift a whale, throw it, splash. Tornado lifts 2 loose objects. Clap closes the sea. Swim.
- Walk, run, jump, mouse look, pointer lock, key list hides, L switch.
- Surf: height 9.6 m, camera roll 0.34 rad. The tentacle attacks after the wait near the ship.

Limits of these tests and known weak points:
- If the player releases the whale while they look at a wall, the throw ends in the wall after about 0.3 s, with a splash. A long throw needs a view along the canyon.
- `play.mjs` sets the view angle directly before the throw. `lean.mjs` does the same throw with mouse moves only.
- For surf and tentacle, the script put the player at a start position and set the view angle directly. All other surf input was keys. No test walked from the start to the ship.
- To aim at the whale, the script read the whale position and then moved the mouse.
- Sound: the signal level is above 0 (0.048 RMS). No person listened to it.
- The water function in JavaScript and GLSL agrees to 2.1e-5 at 256 points (largest value 44.7), final build.
