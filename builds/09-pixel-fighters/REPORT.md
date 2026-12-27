# Report: showcase 09, pixel fighters

Open `index.html` with a double click. It is one file (644 KB). It needs no network.

## Result in short
- Three fighters (dancer, gunslinger, rogue). Each one has idle, run, dodge, hurt, fall and 6 attacks.
- Two arenas from the prompt (meadow with bell, stone plaza with compass star) and one evening arena for frame d.
- Two enemies: the pot plant with two sword leaves, and the small cloud.
- Showcase mode: 21 moves (6 attacks and the dodge, for each fighter). Each move plays at full speed, then again in slow motion.
- The nine moves that the prompt names: fan slashes = Opening Fan, Returning Fan, Twin Petal Cut. Whirlwind kick = Whirlwind Kick. Back flip = Back Flip (dodge). Dagger combo = Left Fang, Right Fang, Cross Cut. Shadow dash = Shadow Dash. Poison bloom = Poison Bloom. Snipe = Long Snipe. Somersault shot = Somersault Shot. Two-gun burst = Two-Gun Burst.
- 6 compare rounds. The log is in `NOTES.md`.

## Measurements
GPU string: `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`.
Window: 1920x1080, scene 640x360, scale 3. The refresh limit was off. A pixel was read back for each frame, so the GPU work is included. The game logic runs at 60 steps per second.

| Test | Frames per second | 99 % of the frames below |
|---|---|---|
| Shot a / b / c / d | 359 / 435 / 418 / 381 | 4.2 / 3.6 / 3.9 / 3.7 ms |
| Fight, meadow | 337 | 5.2 ms |
| Fight, plaza | 320 | 5.9 ms |
| Fight, evening plaza | 293 | 6.8 ms |
| Showcase, high | 295 | 6.5 ms |
| Showcase, low | 281 | 6.9 ms |

Two earlier runs of the same tests gave 306 to 427 for the fights and the showcase.

The target was 50. On a usual screen the display limits the rate, for example to 60 or 144.
The low quality is not faster on this GPU. The speed is probably limited by the CPU here; I did not measure that separately. The page opens in about 1.6 s.
Raw data: `final/perf.txt`.

## Tests
`node tools/play.mjs`: 60 tests, 60 passed (list in `final/log.txt`). It uses key events in headless Chrome.
It covers: each key, the J J J chain, K, hold K, dodge, dodge attack, input buffer, hit boxes, hits, waves, slow motion for the last hit, fall and return, bell, pause, quality switch, all 21 showcase moves, sound signal, sound off, a different window size, whole pixel blocks, no invalid number, and no console error.
- The dancer sprite in shot a has 24 colours and an outline colour, or fewer. Only this one cell was counted. The shader uses one palette row for each model.
- A picture of the hit boxes showed a defect: the clouds sank below the ground after a jump. This is corrected, and test 60 checks it.
- The state `?shot=a` gave the same picture two times (same MD5).
- The test cannot judge how the sound sounds. Nobody has listened to it.
- Nobody has played the game by hand. The feel of the controls is not verified.

## How the picture is made
1. Each fighter is a small 3D rig. Arms and legs use inverse kinematics. Hair, sleeves, cape and feather are spring chains.
2. A camera without perspective draws the rig into a small cell. Each final pixel is selected from 3x3 samples, set to a palette of 24 colours, and gets a dark outline of 1 pixel.
3. Moves are key poses in `src/moves.js`. A new move needs only new keys.
4. The rig moves at 60 steps per second. The sprite picture changes 20 times per second in a move, 15 in a run, and 12 when idle.
5. The arenas and trees are painted pixel by pixel at load time from a fixed seed. Effects are small shader shapes with dither patterns.

## Open points that I decided
- Cells are 160x160 pixels, not 96x96. Long hair and wide kicks were cut off at 96. The fighter itself is about 60 to 75 pixels high.
- The scale is a whole number. Shot c uses scale + 1, because the reference is closer to the fighter.
- "Automatic resolution scale" is an automatic change to low quality below 48 frames per second. Low quality uses 2x2 samples in place of 3x3. The scene stays at 640x360, because another size breaks the whole-number scale.
- Hit stop is 4 to 6 frames for single hits. Moves with 3 or more quick hits use 2 or 3 frames for each quick hit, and 6 for the last one. With 4 frames, these moves stop too often.
- There are no levels of detail. The scene has no far objects. Sprites and effects use instancing.
- The titles are in English. The reference has Japanese titles.
- Extra keys: T arena, H hit boxes, L quality, N sound, Esc or M pause with the key list, arrow keys move.
- The enemies come in waves without an end. The fighter stands up again after a fall. There is no score and no end.

## What is still worse than the reference
Pictures: `final/all.jpg` and `final/a_cmp.jpg` to `final/d_cmp.jpg` (reference above, this build below).

**Frame a (dancer, meadow)**
- The tree trunks are longer and wider. The crowns show less light and shadow between the clumps.
- The sword leaf is one wide, light blade. The reference has thin blue-grey blades.
- The dancer has a red arc above the head that the reference does not have. The kick is less easy to read.
- There are more small white flowers below the cloud, and fewer pink ones near the path.
- The bush at the lower right has fewer and smaller pink flowers. The dry grass has a less clear edge and covers less area.

**Frame b (gunslinger, plaza)**
- The guns are simple tubes. The guns in the reference have more detail.
- The two bullets are farther from the gun. The muzzle light is a dotted disc with a cross.
- The stones have fewer long light tiles, and their colour is more even.

**Frame c (hit effect)**
- The hit plant is to the right of the wheel and has its normal colours. In the reference it is below the wheel and nearly white.
- The gunslinger looks to the side with straight arms. The reference has a tighter body shape.
- The blue wheel stands upright. The reference has it tilted. The orange sparks behind the gunslinger are not there.

**Frame d (rogue, poison)**
- The rogue is about 15 % smaller than in the reference.
- The light stones are brighter and more yellow than in the reference.
- The rogue has a simpler pose and no poison plant in the hand.
- The light is even. The reference has warm light at the edges, and a dotted pattern on the dial floor.
- The yellow star lines are weaker, and there is less glow.

## Not done
- No real levels of detail and no change of the scene resolution (see the open points).
- No test on a visible screen, no test with real speakers, no test in Firefox or Edge.

## Rebuild
`node build.mjs`. Stills: `node tools/shot.mjs a,b,c,d NAME`. Moves: `node tools/seq.mjs dancer`. Speed: `node tools/perf.mjs`.

## Time and cost
48 minutes. Cost: $11.61 (measured just before the final message).
