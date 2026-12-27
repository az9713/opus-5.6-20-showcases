# Compare log (internal)
Before round 1 (shots/w0, w1): the hole alone, then the hole and the planet. Compile time of the tile shader went from 25 s to 6 s (one loop over the crack sizes, loop bounds from a uniform).
Round 1 (shots/w2), three largest differences for each frame:
- a: engine light hides the ship; the lava is a red web with yellow-white rivers, reference has fewer orange lines and more dark rock; clouds are lumps, reference has thin spiral streaks.
- b: the ship shows its top and stands upright, reference shows the back and the belly; disk is flat orange, reference has cream light and dark bands; clouds are white and thick.
- c: disk is white, reference has gold and black streaks; dotted patterns on the far arch; no dark gaps near the camera.
- d: ring is outside of the picture; the star field is noise; pieces are all the same bright orange.
Round 2 (shots/w3):
- a: ship still dark behind white engine disks; clouds are now too weak; many thin red lines everywhere, reference has side branches only near the rivers.
- b: hot-air layer makes the ship white, reference ship is dark violet; ground is smooth dough, reference is rough; disk fibres are too smooth and too dim.
- c: front gas is a bright sheet, reference has black gaps and lumps; halftone noise; ship is a silhouette.
- d: a false second star ring inside the black area (integration error of paths that turn back just outside the horizon; now decided with b against 2.598); ring is good; pieces too orange.
Round 3 (shots/w4):
- a: disk is made of long smooth ribbons, reference has short, wavy, ragged threads; space is blue, reference is almost black; clouds and dark rock too weak.
- b: lake is too large and mauve, reference shows a small basin with gold glitter; ground too smooth; ring line is a row of dots (moved to the full-size pass now).
- c: gas in front is one flat bright sheet without dark gaps.
- d: ring is white everywhere, reference is white only on top and gold-brown at the sides; pieces fly too far.
- Also: canyon had missing tiles (tile height was 0 before the first bake, so the view test threw the tile away).
Round 4 (shots/w5, w6):
- a: front of the disk is as bright as the arch, reference front is dark brown with thin threads; lava lines have no dark crust next to them; clouds are thick worms, reference has fine streaks.
- b: basin reflects as one flat sand colour, reference has dark water with gold points; ship shows square plates; no snow-grey haze layers on the horizon.
- c: better (bumpy surface close to the camera instead of fog); still too few black gaps; ship too small.
- d: sides are gold now; the dark ring edge has a net pattern; reference has the bright bridge on top inside the picture.
Round 5 (shots/w7 and the flight pictures shots/play2):
- Flight: F.r was overwritten by the right-hand vector: black picture. Fixed.
- Flight: disk turns dark when the resolution goes down (noise detail followed the pixel size). Detail size is fixed now.
- Flight: nothing visible between r = 1.05 and the end, the shadow fills a 50 degree view. View angle opens to 100 degrees near the horizon.
- a/b: too many large stars; b: water looks like sand (mirror light lobe too wide). No arches yet.
Round 6 (shots/w8, w9; steps in the shaders reduced for speed, picture is the same to the eye):
- a: bright lumps at the outer edge of the front disk; clouds look like worms; rock on the night side is blue-black, reference is grey-brown.
- b: basin still sand-coloured; ship plates in strong light-dark squares; mountains at the horizon too low.
- c: gaps between streaks still brown, reference black; far arch has a line pattern.
- d: ring too even; reference has a pinch at the top and more blue in the star streaks.
Round 7 (shots/w10, w11):
- a: front disk still lighter than the reference; cloud spirals are 4 to 6 thick arms, reference has more than 10 thin ones; lava rivers thinner than the reference.
- b: ground and basin are dark now (good); squares on the hull stay; no gold path on the water below the ship.
- c: streaks too white; far arch smaller contrast; no milky haze at the right.
- d: ring too white; no pinch at the top; loose plates too large and too few small ones.
Round 8, last (shots/w13, w14, w15): the disk has a ragged edge now, and the outer front part is darker. The remaining differences for each frame are in REPORT.md.
