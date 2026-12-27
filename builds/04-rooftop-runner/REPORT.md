# Report: rooftop runner ("Tin Roof Express")
Open `index.html` with a double click. The file has all code and needs no network (tested with the network off).

Keys: left/right or A/D change the lane. Up or Space jumps. Down or S slides. Swipe does the same on a touch screen. L changes the quality. M or Esc opens the menu.

## Result
- Size of `index.html`: 684,135 bytes.
- Compare rounds: 8 (the maximum of the prompt). `NOTES.md` lists the three largest differences of each round.
- GPU string: ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Frame rate at 1920x1080 (`final/perf.txt`):

Each cell: mean frame rate, time that 95 % of the frames stay below, scale of the picture (1.00 = 1920x1080).

| Section | High, automatic scale | High, scale 1.00 | Low, automatic scale |
|---|---|---|---|
| brick | 56.2 fps, 21.8 ms, 0.93 | 50.9 fps, 22.7 ms, 1.00 | 91.3 fps, 14.2 ms, 0.70 |
| tunnel | 81.7 fps, 16.6 ms, 1.10 | 87.3 fps, 14.3 ms, 1.00 | 144.0 fps, 7.3 ms, 0.70 |
| bridge | 54.4 fps, 22.3 ms, 0.96 | 55.7 fps, 22.2 ms, 1.00 | 100.8 fps, 14.5 ms, 0.70 |
| avenue | 60.1 fps, 21.8 ms, 0.89 | 51.5 fps, 21.6 ms, 1.00 | 89.6 fps, 14.2 ms, 0.70 |
| square | 61.5 fps, 21.5 ms, 0.89 | 51.4 fps, 22.4 ms, 1.00 | 94.2 fps, 14.4 ms, 0.70 |

The lowest mean on high quality is 50.9 fps (brick street, scale 1.00). The target was 50 fps. The slowest 5 % of the frames take 14.3 to 22.7 ms or more, so single frames fall below 50 fps. The first measurement gave 46.1 fps in the brick street; a smaller mirror picture (0.5 and not 0.6 of the screen size) corrected this. The browser draws at most 144 frames per second on this screen.

## Tests
`node tools/play.mjs` plays the game in hidden Chrome with simulated input: 34 of 34 passed on the final file. The log is `shots/play/log.txt`. The tests cover: the start button, each key, pause with Esc and M, Continue, L, four swipes with touch events, slide below a high barrier, jump over a low barrier, both hits (minus 5 coins and a stumble), a jump over a gap, a fall (minus 10 coins), the sound signal, a bot that runs two laps through all five sections with no hit and no fall, the same world on a second load, the same picture one lap later, no NaN and no console error.
The sound was tested only as a signal level. No person listened to it.
`node tools/shot.mjs ROUND abcd` makes the four fixed pictures. `final/` has them at 1920x1080 and next to the reference frames (reference left, build right).

## What is worse than the reference frames
- a (brick street): The bricks and windows on the left repeat and have clean edges; the reference has more different, worn parts. The buildings on the right are flat and dark. The roofs have fewer small parts, and the reflection of the runner is weaker. The clouds are thinner.
- b (tunnel): The lower wall has no dark green tiles, and the shell looks like wide panels and not smooth steel. The reference has softer light and a train roof with round edges. The track bed is simple.
- c (bridge): The glass towers on the left are too bright and too regular; the reference has dark towers with a few reflections. The sun is higher at the picture edge, so the glare removes the clouds on the right. The stone of the near towers has long, thin blocks. The side platform on the right has less light between the shadows.
- d (square): The street is narrower and has fewer cars and people. The shop fronts below the screens repeat. The runner jumps with straighter arms, and the body is less compact than in the reference. The two news bands cut each other's text at the corners of the buildings.
- All: The runner has a thick, bent cloth surface but no fine fabric folds, no real cloth simulation and simple hair. The face is almost a plain shape; the game camera sees only the back.

## Open choices that I made
- Trains drive at 10.5 to 15 m/s and the runner adds 8.4 to 13 m/s, so the speed rises from 18.9 m/s towards 28 m/s.
- The city is a loop of 1,720 m: brick street, tunnel, bridge, avenue, square. The level (gaps, barriers, coins) does not repeat with the city.
- A fall between trains does not end the run. The runner loses 10 coins and comes back on the nearest roof after 0.62 s.
- The sun direction is the same in all sections.
- Cloth: the hood and the hem hang on spring bones, and waves in the shader move the sleeves and the hem.
- Reflections on the roofs come from a second picture below the roof plane; other parts use a cube map that the game renews in small steps.
- The packages three.js and esbuild are a copy from `builds/18-fjord-jet`. There was no install. The vehicle shapes come from `builds/10-giant-city`.

## Not done
- Models have no separate shapes for far distances (LOD). Instead, the game hides city parts that are far away, uses instances for trains, cars, people and coins, and filters small shader details by distance.
- The size of the picture was tested at 1920x1080, 1280x720 and on a touch page of 844x390. No real phone was tested.
- No person played the game. A bot and simulated input played it.
- The cloth has no collision and no full simulation.

## Time and cost
65 minutes, about 16 of them only for the GPU lock of another build. Cost from `tools/usage.py`: 11.51 USD ($9.80 for the build, $1.71 for one review by the advisor), read before the last lines of this report.
