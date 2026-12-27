# Notes: giant city
Each round: reference above, build below, in `shots/rN/cmp.jpg`. The three largest differences are listed.

## Round 0 (grey-box city, `shots/g0`)
1. No hands, vehicles, helicopters, office room. 2. The painted advertisement is not in view a. 3. The windows are too light.
## Round 1 (`shots/r1`)
1. View b looks past the glass wall (camera at the wrong z). 2. Hand a is too small, its lines are black; hand d is too far away and the helicopter goes through it. 3. Red wall with the advertisement is not in view a; explosion c is white without orange.
## Round 2 (`shots/r2`)
1. d: the tail goes through the forearm, the helicopter is 1.6 times too small, the deco wall has windows that are too large. 2. b: the hand is not a fist, the glass below shows no reflected city. 3. c: the fireball is one yellow-white area without structure; a: the taxi shows only its floor.
## Round 3 (`shots/r3`)
1. d: no sleeve is visible (the arm is thicker than the sleeve), the exhaust pipe goes through a finger, the helicopter points too much to the camera. 2. Windows have black and white dots (equality test of floats in the room shader). 3. b: the fist is open, furniture is too small, no city reflection in the glass.
## Round 4 (`shots/r4`)
1. d: the sleeve shows its inner side, thus the arm end is visible (triangle order was wrong); thumb does not touch the tail. 2. Dots in windows are still there (interpolated seed goes into a hash; now it is rounded). 3. b: fist is open at the thumb, glass has little reflection, dust is too bright.
## Round 5 (`shots/r5`)
1. d: the helicopter is not in the picture (the first grab used the wrong matrix). 2. a: lines of the palm have sharp corners. 3. b: glass pieces are too few and too large, the darkest areas are too light (level at 2 %: 24 against 5 in the reference).
## Round 6 (`shots/r6`, and the first test game in `shots/play`)
1. Trousers hide the shoes when the player looks down. 2. The hand with a vehicle goes into a wall that is nearer than 20 m. 3. Skin in full sun is too bright.
Frame rate problem found in round 6: 55 frames/s in a fight, because each piece was compared with all 1477 buildings. A grid of 40 m cells gives 119 frames/s.
## Round 7 (`shots/r7`)
1. b: the glass below the room shows no sunlit city. 2. a: skin is too pink, brick block on the right has too many light blinds. 3. c: the fireball is smaller than in the reference and lights the wall less; d: the stone of the left tower is too yellow.
## Round 8 (`shots/r8`), the last round
1. b: the reflection of the city in the lower glass is still weak. 2. b: the broken panes have no pointed remains in the frame. 3. d: the hand is stretched along the tail; in the reference it holds the tail with a compact grip.
Corrected after round 8: the sleeve of the left hand showed its inner side.
