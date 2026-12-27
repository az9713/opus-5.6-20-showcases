# Decision, 2026-12-26: the project owner chose Godot 4 on a hidden Windows desktop
The Godot version is in `godot/`. `tools/hidden.py` starts Godot on the hidden desktop. Test result: Vulkan Forward+ on the RTX 3050, 447 frames per second with one box at 1920x1055, picture saved, one key event received, no window on the normal desktop, stop after a timeout works. A window with a title bar is only 1055 pixels high there.

# Old three.js version (stopped)
The agent started this showcase in three.js, but the prompt orders Godot 4. The main session stopped it. This is an unfinished three.js version: a shared world (`src/`), 6 art styles in work (`src/styles/`), and test pages `page_*.html`.
Known fault: `src/main.js` line 23, `worlds[nb].gateGeo` stops the script with the `only` option. Correction: `worlds[nb]?.gateGeo`.
Choices: Godot 4.7.2 on a hidden Windows desktop, Godot with a download of the web export templates, or continue this three.js version.

# Godot version: notes of the rounds
Method: painter and critic are the same agent (BRIEF.md forbids sub-agents). The critic part is written here before each correction. The 3 camera positions are s = 4, 15 and 30 m in each world (`tools/tri.sh ROUND`). Pictures: `shots/rN/`.
Grey world first: `shots/g_grey/` (house, path, bay, town, mountain, gate, dog are at the places of the references). Change after it: olive tree to the left, so that the house is free.

## Round 1, critic
Pointillism: (1) the sky is even confetti, the reference has large clouds with a warm top and blue holes; (2) the pine is a spiky dark mass without light top and dark lower side, the bushes are flat pale yellow; (3) flowers are spread evenly and values are too light, the reference has red flower groups, dark blue shade and shadow bars on the path.
Woodblock: (1) the cloud bars are not horizontal; (2) the mountain has a blunt top and no mist at the foot; (3) the bushes are hairy balls with one repeated pattern, the irises are too large.
Tenebrism: (1) all is equally dim, no strong beam that cuts forms out of black; (2) the lantern posts are broken into dots; (3) the grass is a fur of equal strokes, no figure in the light.
Art deco: (1) the liner shows its narrow front, the reference shows the large side; (2) the pines are sharp dark splinters; (3) the fans hide the house and the light beams stop with a hard edge.
Op art: (1) the ground stripes break into spots and dashes; (2) the pines are black plates; (3) the mountain lines are ragged and all areas have the same line density.
Dada: (1) the text is mirrored; (2) the half-tone and the engraving are enlarged and blurred; (3) too tidy, few large letters and no absurd objects.

## Round 2, critic (corrections of round 1 are in these pictures)
Pointillism: (1) too few flowers, large areas of one green; (2) no shadow bars on the path; (3) no canvas between the dabs, shutters and windows of the house are blots.
Woodblock: (1) sky too dark, the reference has cream to the middle; (2) no mist at the foot of the mountain; (3) near bushes are large dark bodies, tufts of grass too few.
Tenebrism: (1) the dog and the left figure are not in the light; (2) lanterns have no glow; (3) windows and shutters are broken into blots, the beam in the sky is weak.
Art deco: (1) ground without shapes; (2) the fans on the path look like flat lines; (3) hard triangle of earth beside the terrace.
Op art: (1) sharp crease at the mountain top; (2) the dog has large spots, the reference has thin contour lines; (3) sky lines all of one width.
Dada: (1) coloured papers have blurred spots, not paper fibre; (2) few readable headlines; (3) few letters and objects.

## Round 3, critic
Pointillism: (1) one green without flowers at the left of the start; (2) shade not dark enough, mountain one flat violet; (3) the figures are columns, the sticks of the parasols are black dots.
Woodblock: (1) small white triangles of snow at the foot of the mountain; (2) bush at the left of s = 15 is still one large body; (3) the gate to the next world is a black box.
Tenebrism: (1) the two figures stand behind the lantern post; (2) the gilt frame gets no light; (3) windows of the house still broken at a distance of more than 30 m.
Art deco: (1) leaves have many small spots, the reference has 2-3 flat tones; (2) the people on the liner look like chess pieces; (3) ground on the left still plain.
Op art: (1) the crown of the near pine hides the sun at the start; (2) half of the town is solid black; (3) lines of the ground are all of one width.
Dada: (1) the posters all show the same text; (2) the teapot is not readable; (3) the umbrella hides the clock at the start.

## Round 4, critic
Pointillism: (1) the sky has clouds only as weak colour change, no bright edge; (2) shaded ground is one dark blue green; (3) foreground dabs cover the canvas completely, the reference shows light canvas between them on the path.
Woodblock: (1) bushes are smooth balls, the reference has scallop leaves; (2) stripes of the sky are regular; (3) dash waves too small.
Tenebrism: (1) dog and grass in the beam are almost white; (2) heads of the figures are blocks and lantern posts are ladders, because the strokes are too long; (3) windows of the house are not readable.
Art deco: (1) beams in the sky end at a hard edge; (2) dog in shade is one flat red; (3) ground at the lower left empty.
Op art: (1) vertical break in the sky behind the walker (found with the look-back pictures in shots/gate); (2) caption hard to read on stripes; (3) left spheres all of the same kind.
Dada: (1) same break in the sky behind the walker; (2) poster text repeats inside one poster; (3) dog low in contrast on the newspaper path.
All: the walk ends beside the wall of the house, the dog is not in the picture.
Corrections of round 4: bright cloud edges and two shade colours (point); smaller scallops, irregular sky lines, longer waves (wood); light of the beam reduced to 72%, lantern to 45% of its white part, shorter strokes on figures, posts and windows (tene); soft beam ends, third tone on the dog (deco); whole-number sky waves, so there is no break behind the walker, three kinds of spheres (op); same sky correction, one clipping for each poster (dada); the walk ends 6.8 m before the end of the path line, in front of the door.

## Round 5, critic (pictures shots/r5)
Pointillism: (1) the bushes at the left are one light green, the reference has more colours in them; (2) the reference has fine dabs far away and white canvas between the dabs, mine has larger dabs; (3) persons are columns.
Woodblock: (1) the bushes stay ball-shaped with few leaf lines, the reference has about 3 sizes of leaf clouds in 3 greens; (2) grass has fewer thin lines; (3) the snow edge has fewer teeth.
Tenebrism (no reference): (1) windows of the house not clear at more than 40 m; (2) the next gate is the brightest object; (3) the mountain is one dark tone.
Art deco: (1) fans have the same angle, the reference turns and overlaps them; (2) bushes are less detailed; (3) green beams weaker.
Op art: (1) ground lines are thinner, so the middle looks grey at small size; (2) the mountain is a smooth dome, the reference has broken ridges; (3) the sea has no rings.
Dada (no reference): (1) half-tone areas look blurred at distance; (2) dog near the paper colour; (3) many equal white edges.
Found in the test film with one picture per second: the terrace wall stood across the path to the house, and the walker went through it. Corrected: the wall now has an opening (kit.gd, _twall). Look: scratch picture list 5:44 to 5:54, path free.
Corrections of round 5: 3 bush colours (point); dog tail held up, because the hanging tail covered a leg in all styles; ridges on the op art mountain (zigzag of the lines and higher crests); turned and overlapped fans (deco); moon light on the mountain (tene); the skies of tene and point have no break behind the walker.

## Round 6 (pictures shots/r6), last look
Better: dog shape, bushes and figures (waist, wide skirt, smaller dabs) in pointillism, fans. Not solved: see the list in REPORT.md. Work on the pictures stopped here.
First frame rate measurement (06:35) is not valid: my own play test ran at the same time. Repeated later.

## Film check
The first complete film showed a jump of the view at each gate (mean change of one frame 16 to 69 of 255, 8 to 15 times the frames before and after). Causes: the heading of the camera used the path to the house at the end of each world, and the next gate appeared in one frame. Corrected: the heading is the same in both worlds at a gate; the gate after the next gate is drawn as a flat shape and its picture appears from 0.3 to 3.2 m after the change. The film was rendered again.
Gate behind the next gate: first a flat colour, then a board with sky, mountain, ground and path in the colours of that world.
Frame rate, second measurement with the GPU lock (08:20): 62 to 264 frames per second (shots/perf.txt).
