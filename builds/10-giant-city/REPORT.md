# Report: showcase 10, giant city ("Sixty Metres Tall")

Open `index.html` with a double click. The file has 711,248 bytes. It needs no network.

## Measured values
- GPU string: `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- Window 1920 x 1080, hidden Chrome, GPU lock taken. Each value is the mean of 9 s. The display limit was 144 frames/s.

| Mode | Stand | Walk | Fight (378 to 385 moving pieces) |
|---|---|---|---|
| High, automatic scale (it went to 1.25) | 89.6 | 85.6 | 81.3 |
| High, scale fixed at 1.0 | 128.9 | 122.2 | 118.9 |
| Low, scale 0.66 | 144.0 | 141.1 | 143.8 |

- In the fight, 95 % of the frames took 16.7 ms or less (high, automatic scale).
- Each walk measurement had one long frame of 174 to 185 ms. A separate 8 s walk at 1280 x 720 had no frame above 40 ms. The cause is not known.
- One earlier run stopped with "Target crashed" when the script opened its third page in one Chrome. That run had two high-quality pages before it. Low quality alone then ran without a fault, also in the last measurement. The cause is not known.
- Compare rounds: 8, after one grey-box round.

## Tests (`node tools/play.mjs`, log in `final/test-log.txt`): 24 of 24 passed
Start button, W, A, S, D, mouse look, Space, left punch (glass), right punch (brick), grab a vehicle, throw with impact and explosion, catch a helicopter with each hand, more helicopters when damage rises, sound signal, L key, Esc, M, Continue button, limit of 400 moving pieces, no NaN, same city on a second load, no console error.
The first run had 1 failure (right punch): the test stood in front of a low roof. The test now finds a brick wall first.
The test puts the giant at fixed positions before some steps. It aims with simulated mouse movements.

The four test views are repeatable: two loads of view b gave the same pixels (maximum difference 0).
After the frame-rate measurement, one correction was made: two floor surfaces at the same height in the office floor (they changed colour between runs). All 24 tests and the final pictures were made again after it. The frame rate was not measured again.

Not tested: a person has not played the game. The pause that follows a lost pointer lock was not tested. The sound was measured (highest level 0.098), but nobody listened to it.
These functions are in the game, but no test checks them: the swing of a held vehicle into a wall, people who run away, cars that bounce at a step, and stops at traffic lights.
The limit of 400 pieces was not reached: the highest count was 259 to 299 in the play tests and 394 in a frame-rate run. Thus the freeze at the limit was not forced.

## What is still worse than the reference
The prompt names the hands as the chance to be better than the reference. The pictures do not show that. In views b and d the reference hand is better: the fist and the grip are more natural. In view a the two hands are of similar quality.

**a (avenue, open hand)**
- The buildings have fewer small parts; the right brick building is one regular grid of windows.
- The palm lines look drawn, and the fingertips are too red.
- The camera sees less of the roof at the lower right; the hand is about 45 pixels (of 908) too far to the right.

**b (fist in the glass wall)**
- The glass below the room shows a weak, dark reflection. The reference shows a clear, sunlit city.
- Broken panes leave no pointed remains in the frame. The ceiling has no hanging parts.
- People and plants are simple shapes. The room has less soft light and less depth of colour. The reference has more and larger glass pieces.

**c (explosion)**
- The bus is a dark, bent box and is difficult to recognise. The fire hides the hole in the wall.
- The fire lights the wall less than in the reference.
- The second helicopter does not burn or fall.

**d (hand holds the helicopter)**
- The hand lies along the tail with straight fingers. The reference shows a compact grip.
- The left tower is a pale, flat block. The reference has deeper piers and more shadow.
- The skin is lighter and has less contrast.

**Game**
- In a fist, the thumb goes a little into the fingers.
- After an explosion, some orange flames stay in the air for about 1 s without an object.
- A hole in a wall is rough: its edge follows blocks of 0.62 x 0.42 m, and the room behind is dark.
- A pushed vehicle uses box collision with 8 corners. Pieces do not collide with other small pieces.

## Decisions that I made
- One world in metres. The giant is 36 times the size of a person; the eyes are at 61 m.
- The hand geometry comes from the pilot (`pilot/01-ocean-splitter`), with a new skin, sleeve, poses and finger contact.
- All names on walls and signs are invented (for example Halvorsen Organs, The Aubrette Hotel, Brindle's Cocoa). They are not the names in the reference.
- The giant bends down automatically to reach the street.
- A maximum of 9 fires burn at the same time; each lasts 150 to 170 s. The police send 1 to 6 helicopters.
- Mouse look also works when the browser refuses pointer lock.
- Physics is a small solver of my own, not cannon-es.

## Time and cost
- Time: 66 minutes from start to this report.
- Cost: $14.59 (API-equivalent), from `python ../../tools/usage.py $(cat .start) agent-ashow10`.
- The ordered text `SHOWCASE-10-GIANT` gives $0.00, because the tool compares the text with the path of the transcript, and the path does not contain it.

## Files
`final/cmp.jpg` (reference above, build below), `final/a.png` to `d.png` (1920 x 1080), `final/hands.jpg`, `final/play.jpg`, `final/frame-rate.txt`, `NOTES.md` (three largest differences for each round), `src/`, `tools/`.
Build: `node build.mjs`. Pictures: `node tools/shot.mjs NAME abcd`.
