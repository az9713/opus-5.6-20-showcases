# Working notes (internal)
Plan, fixed before the first code:
- Deferred renderer: G-buffer (albedo; oct normal, roughness, metal; light-through, ao, emission, kind) + one light pass. 2 live shadow cascades + 1 static world shadow map, baked when the weather changes. Half-size AO and half-size volumetric air. Temporal upsampling. Probe: forward version of each material, one cube face per frame.
- Photo mode: 64 full pictures with different sub-pixel, lens, shutter and noise offsets, mean value. Shots a to d use the same path.
- Plants: sprays and fronds modelled leaf by leaf, photographed into texture arrays; trees from trunk mesh + cards; third level = photographed tree. Instances in one data texture, lists of numbers in a second one, gl_InstanceID.
- World: closed lane of about 2.4 km, trees in a band of 55 m on each side. Zones: cedar, tea house, maple, bridge, bamboo, slope with guard rail.
- Sky visibility volume 4 m x 4 m x 4 m from the tree crowns (JS).
- Ground: nested grids with height texture; litter texture photographed from modelled leaves; real leaves near the camera.
- Car: B-spline loft from control lines, wheel arches and cockpit cut in the shader, joints in the shader.

# Compare log
Grey-box and first lit picture came together (shots/g0). Three largest differences:
- all: much too dark; the forest interior has no bright haze behind the trunks; the paint reflects black.
- a: hump lower than the reference; diffuser box hangs below the car; b: bamboo culms not visible, no backlit green.
- c: the car left the lane; no trails, no rail visible; d: wind screens are large black plates; one round dust ball.
Round 1 (shots/g1), largest differences:
- a: haze grey and flat, no yellow-green light in the leaves; ruts look like black strips; rear end: exhaust and diffuser hang free below the body; spokes too thin; lamps orange.
- b: leaves do not glow, grove dark, dust layer grey; c: no trails, rail not visible beside the car, too much blue haze; d: seats hidden, wind screens are plates, dust is one ball, trunks too red.
Round 2 (shots/r1), largest differences:
- a: reflections on the paint are weak and blurred; sun patch orange beside black shade; rear lamps still orange (cause: tone curve).
- b: only the top of the grove glows; leaves form large flat fans; litter grey; c: no trails (cause: list of positions never grew), rail dark, sky darker than the reference.
- d: everything orange; seats hidden by the back wall of the tub; dust still one ball; maple leaves about two times too large.
Round 3 (shots/r2), largest differences:
- a: leaves flat and light green, no dark parts (cause: glow term without shadow; sprays without gaps); fern frond photographed as one solid leaf; car smaller in the picture, paint too blue, rear lamp about two times too high.
- b: culms hidden, leaves in dense fans, ground green-black; c: trees too green and bright, car too near to the rail; d: two black plates are the inner walls of the front wheel housings, which come out of the bonnet; camera too low.
Round 4 (shots/r3), largest differences:
- a: ground in the shade is black-grey, sun patch full of white stones; wheels like polished gold, not matt bronze; fern fronds too wide and too open.
- b: litter pale grey, reference dark brown; more motion blur than the reference; paint nearly black; c: rail too dark; sky area larger than in the reference; d: dust cloud too small, bank behind the trees not bright.
Round 5 (shots/r4, tour1, close), largest differences:
- a: ferns had the form of wide leaves; background conifers too pale; leaves have a white shine at flat angles. b: same shine on the litter. c: nothing new. d: grass blades are wide and yellow, look like toy plants.
- not in a reference: tea house end wall is a blank white area; rain lines not visible; dust at 20 km/h hides the car.
Round 6 (shots/r5), largest differences:
- a: ground of the shade darker than the reference, background without bright haze, paint reflections less sharp. b: litter now too dark. c: larger sky area, car body darker. d: trunks brown and low in contrast, reference has black trunks before a pale yellow bank.
- rain not visible: the temporal filter removes thin lines. Repair: rain is drawn after the filter.
Round 7 (shots/r7), largest differences:
- a: reference ground is smoother brown soil, background trees further away; b: reference has more light on the grove and the ground; c: sky area larger, car body darker; d: guard rail at the right is not in the reference, dust cloud smaller.
- Variants of place and sun direction were compared for a and d (20 pictures each). d moved from lane part .225 to .93, because the sun reaches the car there.
Round 8 (shots/r8, 64 samples, 1920 x 1080): b and c brighter, sky of c darker. Limit of 8 rounds reached. What is still worse: see REPORT.md.
Three largest differences that stay after round 8: (1) a and d: background trees have less depth and other forms than the reference; (2) b: leaf cards at the lane edge look flat; (3) c: larger sky area and darker car body.
