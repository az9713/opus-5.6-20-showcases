# Compare log (internal)
Shot list: see SHOTS in src/timeline.js. All shots are one camera move without a cut.
| Shot | Start s | End s | Year | Content |
|---|---|---|---|---|
| dawn | 0 | 4 | 0 | birds, an acorn falls on the soil at 2.35 s |
| macro | 4 | 8 | 1 | shell opens, root, stem, first leaves |
| young | 8 | 14 | 5 to 15 | thin tree, two autumns (9.1 to 10.9 s, 11.8 to 13.3 s) |
| storm | 14 | 20 | 30 | rain, lightning at 14.90, 17.18 and 18.75 s, branch breaks at 17.30 s |
| summer | 20 | 27 | 50 | swing, sunset, fireflies from 23.4 s |
| autumn | 27 | 32 | 70 | leaves fly to the camera |
| snow | 32 | 36 | 85 | snow on ground and branches |
| spring | 36 | 40 | 100 | sunrise, camera goes down to the moss and the new acorn |

Grey-box: the first full version (shots/grey, 40 stills, one each second) was the check of camera and timing. The camera was kept.
Round 1 (shots/w0), largest differences:
- a: moss hides the acorn; leaf lobes are sharp like maple; grass behind too high and yellow-green.
- b: picture too dark; ground black, no pools visible; branch structure visible but crown thin.
- c: crown thinner than the reference; less yellow and red variety; leaves in the air small and few.
- d: firs green-white, brown grass dots on the snow; autumn leaves still fly in the snow; tree top cut.
- other: stem at 8.7 s too thick and dark; last shot: moss in the shadow of the trunk, acorn not visible; dusk too red.
Round 2 (shots/w1), largest differences:
- a: grass wall behind too high; soil lumps sharper than the reference; leaves lime yellow.
- b: no pools in front (reference: a wide pool); ground almost black; splash dots look like snow.
- c: fewer and duller flying leaves; crown colours less strong; tree top cut; sun disc too large.
- d: snow too bright, the reference is mauve and darker; only 8 % sky, the reference has 25 %; tree top cut.
- other: the first leaves stay on the top of the 5-year tree.
Round 3 (shots/w2), largest differences:
- a: soil too dark at the lower edge; lumps smaller; grass band more yellow.
- b: the pools reflect almost black; crown olive and flat, the reference is dark green; corners too dark.
- c: everything yellow, the reference has red and orange leaves on dull brown grass; few large leaves near the camera.
- d: forest nearer to a wall, the reference has open groups; snow surface smoother; brown dots at 33 s.
- other: thin straight lines from the crown to the upper right (error: hidden vertices at one screen point); bare tip at 8.7 s; camera move at 37 s too fast.
Round 4 (shots/w3), largest differences:
- a: moss strands look like short grass, the reference has soft moss pads; a first leaf has a dark gap; bottom of the picture still darker.
- b: crown lighter and more even than the reference; rain denser; pool smaller.
- c: sky without cloud pattern; crown darker inside and less yellow at the sun side; large leaves near the camera are few.
- d: forest is a closed line; firs carry less visible snow layers; tree more twisted than the reference.
- other: orange leaves of the second autumn still fly in the storm; spring grass neon yellow.
Draft 1 at 640x360 (1,200 frames, 101 ms per frame, shots/d1.jpg, tools/pops.py). Faults found and corrected in round 5:
- 8.2 s: one full-size leaf of the tree in front of the macro camera. Leaves are now small in years 1 to 5.
- 11.03 s: tall grass stalks went away in one frame (step at uGold .25). The change is now smooth.
- 14.90, 17.20, 18.77 s: lightning. These jumps are correct.
- autumn crown pale and flat; swing ropes too thin to see; moss strands too long.
Round 5 (shots/w4, w5), largest differences:
- a: soil in front darker; more moss; stem straighter than the reference.
- b: even light in the crown; pool smaller.
- c: crown wider and lower, the reference is a compact ball; leaves near the camera smaller.
- d: branches too wavy, fine straight twigs missing (corrected: twigs added, chains smoothed more); closed forest line.
- other: new acorn not visible enough (camera now goes nearer).
Round 6 (shots/w6 to w9 and draft 2, 1,200 frames, 83 ms per frame), largest differences:
- a: moss still looks like short grass; one soil lump in front is flat and dark; the reference has a wider lump structure.
- b: tree smaller in the picture, crown lighter; water between the grass is less visible; no large pool.
- c: crown more regular and lower than the reference; fewer red leaves; the leaves near the camera are smaller.
- d: closed forest line and more light; main limbs still more wavy than the reference; twigs now visible.
- corrected: later wound closed with a ring of bark; swing ropes thicker; torn wood longer; focus follows the trunk between 37.6 and 38.5 s; fewer grass tips in the snow.
- left: at 38.2 s a leaf group hangs near the lowest limb and its thin twig is not visible.
