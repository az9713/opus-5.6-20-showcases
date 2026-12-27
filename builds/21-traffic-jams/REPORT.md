# Showcase 21 - jams from nothing

## Result
- `index.html` (2.1 MB): the simulator. Open it with a double click. It needs no network.
- A ring with 22 cars, and a city model with 200 to 5,000 cars on 48 km of streets. The invented name is Kembara Bay.
- `?shot=a` to `?shot=d` show the four fixed pictures. `final/` holds them at 1920x1080.
- `NOTES.md`: the eight picture rounds (the maximum of the prompt), the grey check, the colour-blind check and the faults found on the way.
- Build: `node build.mjs`. Map data: `python data/bake.py`.

## Not checked: frame rate and look on the RTX 3050
The build machine has no NVIDIA GPU. **The target of 50 frames per second at 1920x1080 with 3,000 cars is not tested.** All pictures and page tests ran with this GPU string:
`ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`
This is a software renderer (1 to 3 frames per second). With the draw calls removed, the other code of the page runs at 45 to 60 frames per second on the same 4 processor cores. That says nothing about the GPU.
To check it: open the page, wait for the city, and type `__stat()` in the console of the browser. It gives `fps`, the resolution scale and the GPU string.

## Ring tests: 7 of 7 passed (`node tools/ring.test.mjs`)
The limits were in the test file before the model and did not change.

| Test | Limit | Result | |
|---|---|---|---|
| 22 cars, 230 m, one car moved 0.5 m | below 2 km/h within 10 minutes | after 174 s | pass |
| Speed of the wave | 12 to 25 km/h, backward | 13.8 km/h backward | pass |
| Highest speed outside the jam | 28 to 45 km/h | 31.3 km/h | pass |
| 14 cars on the same ring | no stop in 10 minutes, speeds within 2 km/h | no stop, difference 0 km/h | pass |
| Collisions | 0 | 0 | pass |
| Same seed, two runs | equal | equal | pass |
| Time step cut in half | wave speed changes less than 10 % | 0.04 % | pass |

## City tests, 30 minutes, 3,000 cars (`node tools/city.test.mjs 30 3000 '{"seed":7}'`)

| Test | Limit | Seed 7 | Seed 11 | Seed 5 | Seed 21 | Seed 33 | |
|---|---|---|---|---|---|---|---|
| No NaN | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Collision in the model (gap to the car in front below 0) | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Car bodies that touch, pairs | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Cars outside a lane | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Cars on the wrong side | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Longest time that a junction is blocked | less than 300 s | 74 s | 85 s | 91 s | 87 s | 75 s | pass |
| Cars in minus cars out = change of the number | 0 faults | 0 | 0 | 0 | 0 | 0 | pass |

- The test of the car bodies compares rectangles in all directions, ten times per second. The rectangle is 4.5 m long, the full length of a car in the model, and 1.7 m wide. In the version before this one the test failed (16, 21 and 19 pairs with seeds 7, 11 and 5). It then looked only two times per second, with 4.3 m. The limit was always 0.
- All those contacts were at two tight U-turns, where a car that came out clipped a car on the way in. Now only one car at a time may be in a tight turn. The program finds these turns itself from the map: 6 of them. The more exact test then found one more place, a street corner. Cars there now stop 2.5 m earlier (0.5 m at one other street).
- Five runs are not a proof for each possible position of cars. They are about 44,000 trips through the city without a contact.
- 2 to 5 cars in 30 minutes had to stop in one step at a stop line.
- Flow against density (`node tools/graph.test.mjs`): pass. It rises to 582 cars per hour and lane at 60 cars per kilometre, and falls to 306 at 121. This is the first 90 s after the streets are filled. After 5 minutes the curve is lower and becomes flat (about 294 to 302 at 34 to 43 cars per kilometre); my runs of that type stop at 5,000 cars and do not show a fall.

## Page tests with simulated input

| Command | Result |
|---|---|
| `node tools/play.mjs hands` (keys, switches, camera, follow, "Who started it?") | 26 of 26 |
| `node tools/play.mjs brake,touch` | 6 of 6 |
| `node tools/play.mjs opening` | 7 of 7 |
| `node tools/fast.test.mjs` (page at normal speed, four window sizes) | 15 of 15 |

Sound was switched on in a test. Nobody listened to it. Firefox, Safari and a real phone were not tested.

## Independent review
A second agent that could not change the code ran all tests and played. Its verdict on the first version was "not ready". Its most important finding: on a fast computer the model stopped for ever at Start (8 of 8 tries). My tests did not see this, because they run at 1 to 3 frames per second. I repaired it and added `tools/fast.test.mjs`. I also repaired the phone layout, wrong sentences at several switch positions, a counter that stayed after a restart, and the opening after a pause. The reviewer did not look at the repaired version again; I ran the tests again.

## What the switches really do
Measured with this program, also when the result is not the expected one. City: mean speed of 3,000 cars, two seeds, 10 minutes after a start of 5 minutes (`node tools/rules.mjs`).

| Switch | Ring, 22 cars | City (10.6 km/h) |
|---|---|---|
| Reaction delay 0 s | still jams, after 336 s and not 174 s | 11.2 |
| Following time 1.5 / 2 s | the jam melts in about 2 minutes | 10.1 / 9.5: a little slower |
| Acceleration calm / nervous | jam sooner / no new jam, but an old one stays | 7.7 / 12.9 |
| Fewer cars | 16: no jam. 18: first stop after 17 minutes | 1,000 cars: 21.2 |
| No lane changes | no effect | 7.1 |
| No signals | no effect | 9.7: slower |
| Steady cars | one car removes the jam. With 24 or more cars it does not | 5 %: 9.2. 50 %: 6.0. They slow the city |

After a change from 3,000 to 1,000 cars the city needs 15 to 20 minutes to become free. The old jams remain for some time.

## Surprise: "Who started it?"
Click a car that stands and press the button. The page follows the chain of stops from car to car, back to the first one, and says why that car stopped: a signal, a junction, you, or nothing. Reason: a driver in a jam sees only the car in front. This makes the idea of the showcase visible for one car. The same record counts how many cars stopped because of you when you brake a car.

## Where the facts come from
- **Map** (OpenStreetMap contributors, ODbL, from `builds/13-street-circuit-sim`): streets, lane counts, turn lanes, speed limits, buildings, water, parks. Traffic drives on the left.
- **Papers:**
  - Sugiyama et al. 2008, [New Journal of Physics 10, 033001](https://iopscience.iop.org/article/10.1088/1367-2630/10/3/033001): 22 cars on 230 m, wave about 20 km/h backward. I could read only the abstract and the press text, not the full paper. Our wave is slower: 13.8 km/h.
  - Tadaki et al. 2013, [New Journal of Physics 15, 103034](https://ir.library.osaka-u.ac.jp/repo/ouka/all/93261/NewJPhys_15_103034.pdf): free speed about 40 km/h, the same wave speed.
  - Stern et al. 2018, [arXiv 1705.01693](https://arxiv.org/pdf/1705.01693): one controlled car on a ring of 260 m with 21 to 22 cars. The spread of the speeds fell from 3.31 to 0.64 m/s and the throughput rose from 1,827 to 2,085 vehicles per hour. Our steady car also removes the stops, but the mean speed stays almost the same (8.7 to 9.0 km/h). We do not show their gain in throughput.
  - Geroliminis and Daganzo 2008, [Yokohama](https://escholarship.org/uc/item/1b07t4q7): the measurement for the shape of the city graph. They report one curve for a whole district, with the maximum near 30 % occupancy. Our curve also has one maximum in the middle. Only the shape is compared; our numbers are not those of a real city.
- **Invented:** the name Kembara Bay, the traffic signals (a rule of this project; the map data has none), where the cars come from and go to, the car shapes, trees and street lamps, the heights of buildings without data.
- **Model:** Intelligent Driver Model with a reaction delay, and a lane-change rule of the MOBIL type.

## What is still wrong
- In a tight U-turn only one car goes at a time. This is a rule of mine, real drivers are less careful.
- The frame rate and the look on the target GPU are not known.
- a: the jam is about half of the ring, not one small cluster.
- b: most red lines are queues at junctions. They are not all "jams from nothing" as on the ring. In grey the waves are visible, but less clear than in colour.
- c: the nearest cars are out of focus, and the lamp light on the roofs is weak because the cars have a strong colour of their own.
- d: the lanes in front are free, but a queue in the other direction is visible at the left. The buildings are plain blocks.
- The cars have no drivers, number plates or turn lamps.

## Deviations from the prompt
- The prompt asks for one builder for each part. One agent built all parts. The reviewer was a separate agent.
- Screenshots come from Chromium with software rendering, not from Chrome with the NVIDIA GPU.
- No paid service was used.
