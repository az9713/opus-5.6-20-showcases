# Chocolate cake - notes

## Shot list (30 frames per second, 480 frames, 1 unit = 1 cm)
| Shot | Frames | Seconds | Action | Camera |
|---|---|---|---|---|
| 1 | 0-89 | 0-3 | the glaze goes over the edge, 8 drips grow, one drop separates at 2.4 s (frame 71) | macro, focus moves down with the drips |
| 2 | 90-179 | 3-6 | the spatula goes from left to right, ridges become flat | 14 degrees above the top, focus on the blade |
| 3 | 180-269 | 6-9 | drips continue, nuts slide slowly in the glaze | side close-up, slow move to the right |
| 4 | 270-359 | 9-12 | drops fall through the rack into puddles, the hand takes the spatula away | wide, slow move forward |
| 5 | 360-479 | 12-16 | the bag makes one peak, moves, starts the next one | low, focus goes to the second peak |

## Compare rounds (largest differences, then the correction)
Round 1, first colour stills.
- Shot 1: view had no left edge; nuts looked like metal stones; sponge looked like stone. New view, softer sponge.
- Shot 2: the hand was outside the picture; glaze lay on the blade as a pink strip; the apron filled the background. Lower camera, thin glaze film on the blade, lower apron.
- Shot 3: nuts like gems; picture too dark; too much black at the rack. Nuts are now part of the glaze surface with a thin glaze colour; more front light.
- Shot 4: blobs at the base looked like a pearl chain; cake too small; person only green. Irregular blobs, nearer camera, shirt visible.
- Shot 5: peaks looked like candles; the ball was too sharp and black; the background was black-green. New peak profile, ball nearer to the camera, bright background.
Round 2.
- Shot 1: cake green-grey; few frost beads; background too light. Neutral light, 16,000 beads, dark wall.
- Shot 2: spatula neck too wide; blade film looked like foil; hand cut off. Narrow neck, glaze painted on the blade with a mask, lower handle.
- Shot 3: nuts too dark; top not visible; front too dark. More nut colour, camera 3 degrees higher, front light 3 times stronger.
- Shot 4: top flat and grey; no hand; nuts too small. Uneven film on the top, hand with spatula in the picture, larger nuts.
- Shot 5: thick peak tips; ball like a bowling ball; red arm in the background. Thin tips, matt brown ball, arm removed.
Round 3.
- Shot 1: the drop did not separate (a thin glaze skin stayed in the pits of the sponge). Steeper lower edge of the glaze.
- Shot 2: skin too orange; blade too wide at the neck; smear too clear. New skin colour, tapered blade.
- Shot 3: nuts too high and sharp; film too even; crease above the drips. Lower nuts, soft ribs above the drips.
- Shot 4: puddles hidden by the rack; tray too dark; arm cut at the edge. Wires farther apart, steel tray, camera 6 degrees higher.
- Shot 5: hand outside the picture; ball too sharp; cylinder-shaped base of the peaks. Hand lower, ball 2 cm nearer to the camera, rounder base.
Round 4, full-size stills.
- Shots 1 and 3: hard vertical crease above each drip; nuts like crystals; sponge grey. Soft distance function, softer nuts with less gloss, warmer sponge.
- Shot 2: noisy edge of the smear; hand and light accepted; picture a little dark. Smoother mask, exposure +0.2.
- Shot 4: the resting hand went through the rack; strap too thick; apron too high. Person 10 cm farther back, thinner strap.
- Shot 5: fingers looked like a stump; second peak not yet visible at 15 s; base ring visible. Hand 0.8 cm higher. The other two points stay.
After the draft film (480x270, each second frame, 240 frames): resting arm partly behind the cake, top of shot 4 less uneven, larger hand move in shot 4, irregular notches at the joint.
Round 5, on final frames (grade only): shadows too light and picture too yellow against the references. New curves in `post.sh`: darker shadows, less yellow.

## Fluid
- FLIP test (`flip_test.py`): Mantaflow with viscosity, resolution 150, 70 frames, 6 CPU threads, 2,993 s. Result: one wide tongue with visible steps, no separate drips (`final/flip-test.jpg`). It is not in the film.
- Shots 1, 3, 4, 5: the glaze is a thickness field on the cake surface, a function of time (`a_glaze.py`). Its outline is a joined distance function of a film front and growing drips. This is the "drips that grow" way of the prompt, with a field in place of curves.
- Shot 2, top: thin-film (lubrication) equation on 512x512 cells, 1,130 steps, viscosity 30 Pa s (`sim_top.py`). The mean ridge size at x = -4 cm goes from 0.25 mm to 0.06 mm between frame 18 and frame 89 of the shot. The first version (90 Pa s) went only from 0.17 to 0.09 mm, so it was replaced before shot 2 was rendered.
