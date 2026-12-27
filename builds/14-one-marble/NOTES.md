# One marble - notes

## Shot list (30 frames per second, 1,260 frames)
| Shot | Frames | Seconds | Action of the marble | Camera |
|---|---|---|---|---|
| 1 | 0-119 | 0-4 | rests, rolls around, crosses 10 gold letters | high still view, then low beside the marble |
| 2 | 120-269 | 4-9 | runs on the red and gold rail around 5 flat gears | from the front of the marble to its rear |
| 3 | 270-479 | 9-16 | hits the first domino at 9.5 s, runs in the gutter beside the wave | low behind the marble, crane up, drop to the centre |
| 4 | 480-629 | 16-21 | sits in the gold cup, the beam goes through it | low at the prism, rises |
| 5 | 630-749 | 21-25 | falls with air drag (limit 30 units/s) | above the marble, turns |
| 6 | 750-899 | 25-30 | enters the water at 25.4 s, sinks | goes around the sphere |
| 7a | 900-1019 | 30-34 | is ball 8 of 15 in the pendulum wave | along the row |
| 7b | 1020-1109 | 34-37 | hits the net at 34.41 s and rides on it | goes up to a top view |
| 8 | 1110-1259 | 37-42 | the camera goes out of the marble to the title | exponential pull back, 0.5 to 20 units |

7a = `s7.py`, 7b = `s9.py`.

## Calculated motion
- Scale: 1 unit = 2.45 cm. The marble is 4.9 cm wide. g = 400 units/s2.
- Domino wave: 4,010 dominoes. Leaning-train model with energy conservation and a momentum exchange at each hit. Result: 38.3 units/s = 0.94 m/s. Real dominoes of this size: about 1 m/s.
- Rail: the speed comes from the height (9 to 16 units/s). Pendulums: true lengths (5.5 to 18 units) for periods of 8/(6+0.35 i) s.
- Net: 61 x 39 masses on a stretched net. The first hit is a contact calculation. After 34.62 s a ring force pumps the wave (artistic choice).
- Ink: velocity grid 64x64x64 with an FFT pressure step, 520,000 dye particles, each drawn as 3 small spheres (1.56 million).
- Caustic: Cycles makes no shadow caustic through a glass sphere with objects inside (test: it appears only when the inside is hidden). `a_caustic.py` traces 6 million rays and puts the result on the paper. The background marbles use the Cycles shadow caustics.

## Compare rounds (three largest differences, then the correction)
1. All shots, first colour stills. (a) Paper grey: warmer base colour, more light. (b) Yellow shown as orange: new base yellow. (c) Spectrum floor white: less power in the rays and the floor.
2. (a) Blades almost black: new glass with lighter tint and translucent part. (b) Ink fell as sand columns: less weight, slower marble, swirl. (c) Thread mass hid the bead net in the marble: 3 threads in each ribbon, 3 rings.
3. (a) No caustic below the hero: traced light map. (b) Blades flat like plastic: more refraction, IOR 1.32, thicker panes. (c) Marble hidden by ink: no ink closer than 1.34 units. Also: letters crossed in 0.6 s: new path, now 0.93 s (2.05 to 2.98 s).
4. Montage with the four references (made again 2 times after corrections). (a) Title view too steep, background marbles cut: lower camera. (b) Disc too small: camera nearer. (c) Spectrum floor grey, colours in the wrong direction: dark floor base, hue aligned with the rays. Also: white glare on the first letters: sun and key light moved.
