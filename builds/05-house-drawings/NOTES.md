# Notes: house drawings and film
## Program and bubble plan (before the walls)
The table `PROGRAM` in `model/house.py` has each room, the target area and the rooms that it must touch.
- West: primary bedroom, bath, closet, one vestibule. It is a quiet zone with one door to the gallery.
- Centre front: study, foyer with stair, dining room. Centre rear: great room (open to floor 2), breakfast, kitchen.
- East: mudroom between the kitchen and the garage, laundry, mechanical room, hobby room. South-east: 3-car garage.
- Floor 2 is only above the centre: bedrooms 2, 3 and 4, two baths, loft, reading nook.
`checks.py` compares the result with the target areas and the links. Sheet A-102 prints target and result.

## Rounds
Each montage shows the reference above and this build below. The three largest differences are listed.
**Round 1 - six sheets against frames a and b.** 87 of 94 checks passed.
1. Seven checks failed: doors against furniture, furniture overlaps, clearance at three tubs, powder toilet at 15 in, one dimension rounding.
2. Dimension lines were white (reference: green). Grid bubbles were cut at the sheet edge.
3. Ghost lines came through the glass. Titles were on the grid bubbles.
Then: 94 of 94 passed. A second look at full size found the black wall fill, labels on walls and tubs, a dimension to a window centre, a garage area of 536 sf in place of 811 sf, view titles on grid bubbles and yellow furniture lines in section 1. All were corrected.
**Round 2 - first film pictures (`shots/round2.jpg`).**
1. White walls were too bright: the battens were not visible.
2. The camera of frame c was on the west side. The garage must be near and at the right.
3. The six sheets were small and their lines were gray. Interior light was too orange.
**Round 3 (`shots/round3.jpg`).**
1. Inner walls faced the wrong side in the light calculation and were gray. The normal is now correct.
2. The first sheet was cut at the left edge in frame b.
3. The house filled the full width in frame d. The rear elevation flew through the house.
**Round 4 (`shots/round4.jpg`).**
1. The floor slabs and ceilings appeared in one frame (pop test: jump 120). They now grow from west to east.
2. The lines of the upper plan were thin above the white walls.
3. The porch lamp gave almost no warm light.
**Round 5 (draft film of 1,800 frames at 640x360, pop test).**
1. The left elevation still flew through the house. It now goes around the south side.
2. Command texts had counts that were not in the model (14 and 64). They are now 6 openings on the south side and 50 furniture items.
3. One command named a hatch that the film did not draw. It was replaced.
Round 5 was a test of movement. It was not a comparison with the reference frames.
**Sheet check after round 5 (four parts of each sheet at full size).** Corrected on the sheets:
1. Two leaders ended in the air (truss, stair risers) and one valley leader ended beside the valley.
2. Lines went through tags and texts: window and door tags on the elevations, two C tags and tag 203 on A-102, "3:12" on A-103, POWDER on A-101, PORCH and BREAKFAST on A-301.
3. The title bubble on A-202 touched grid bubble D. One smoke alarm was on a bed.
The window check now accepts a tag at any place inside its opening. Before, it wanted the exact center, and the tags moved off the center bars.
**Round 6 - final film against frames a to d (`final/compare-a.jpg` to `d.jpg`).**
1. Frame a: texts are smaller, and the title block takes space at the right.
2. Frame c: the lines of the upper plan are difficult to see above the white walls; no driveway or porch slab yet.
3. Frame d: the view is steeper, and the siding has no horizontal boards.
