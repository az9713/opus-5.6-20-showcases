# Compare log (internal)
Round 1 (shots/w1), first complete version. Three largest differences for each frame:
- a: hit effect covers the kick pose; tree crowns too high and too dark; grass too yellow and too strong in contrast, dry grass starts too far left.
- b: face is hidden (head turned away), arms not spread; outer gold band too near the centre, garden visible; stone colour has large dithered spots.
- c: gunslinger too high above the ring; light-blue copies too strong; hit wheel has too many thin spokes, rays too thin.
- d: purple wheel ring too thick and star too thin; too much moss on the dial; no purple ring under the feet.
Also: text was upside down, health bar and hit counter visible in the comparison frames.
Round 2 (shots/w2). Clear improvement in all four frames. Three largest differences:
- a: the kick is hidden by white wind rings and the leg does not point at the plant; tree crowns still too high, trunks too long and round; bush at the lower right too dark, tiny white flowers too many, wide lit area at the upper left without blades is missing.
- b: arms not spread to both sides, shots too thin and small, no double shot in front of the gun; grey-blue stones have no soft light; tree and grass visible at the lower left.
- c: gunslinger still too high and shown from the front, must lean back with legs forward; light-blue copies must go; hit wheel must have four spokes and a solid star; ring thinner and larger.
- d: rogue too small in the pose (must kneel wide with a big dark hood); wheel star too thin; light yellow star lines and sparkles are missing.
Fault: the font table had one byte too many, all letters were wrong. Corrected.
Round 3 (shots/w3). Clear improvement: frame b and frame c now have the same pose as the reference. Three largest differences:
- a: dry grass is spotty, reference has one closed area with a clear edge; tree crowns are one flat mass, reference has separate light clumps; too many white flowers below the cloud.
- b: guns look like tubes; stones too even; muzzle light is a dotted disc, reference has a clean shot shape.
- c: hit wheel has no visible spokes; rays all have the same length; plant does not tilt as far as in the reference.
- d: moss too strong; the yellow star lines are thinner than in the reference; rogue still about 15 % smaller.
Move sheets (shots/seq_*.png) showed: hits came 0.03 s before the slash was visible, large hit wheels covered the fighter. Both corrected. Arms now stretch up to 24 % in the middle of a swing (smear frame).
Round 4 (shots/w4). Small improvement: closed dry grass area, darker guns, softer moss, visible star in the purple wheel. Three largest differences:
- c: the light disc is drawn over the hit wheel and hides its spokes; all rays equal; letter D looks like O.
- a: grass blades finer than in the reference; tree crowns still without separate clumps.
- d: rogue smaller than in the reference; stone has no soft warm light spots.
Round 5 (shots/w5). Improvement in frame c only: the hit wheel shows spokes and a solid star. The letter D is now clear. Three largest differences:
- b, c, d: the stone cracks are curls; the reference has long, nearly straight, broken lines.
- a: the two tree crowns join into one mass; the reference has two crowns with large light clumps. Petals around the dancer are too small to see.
- c: 7 thick rays and a damage number; the reference has 6 thinner rays and no number.
Round 6 (shots/w6). Small improvement: straight cracks, separate crowns, 6 rays, no number, lower dancer. Three largest differences that stay:
- a: tree trunks are longer and wider than in the reference; the sword leaf of the plant is one wide blade, the reference has thin blue-grey blades.
- c: the plant stands to the right of the wheel and is dark; in the reference it is below the wheel and nearly white from the hit.
- d: the light is even; the reference has warm light in the corners and a dotted dial floor.
The change from round 5 to round 6 was small, so I stopped here.
After round 6: clouds sank below the ground after a jump (seen in the hit box picture). Corrected in stepEnemy. The four shots were made again; the look did not change.
