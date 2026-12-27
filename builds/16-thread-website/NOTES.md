# Notes: compare rounds (reference above, build below in final/)
## Round 0 -> 1. Largest differences
1. Hero: ribbons have corners, dark side is almost black; the reference is bright and smooth. Fix: B-spline paths, more threads, green dark side with a luminance limit.
2. Weave: strands look like short plastic pieces. Fix: thinner, longer weft floats, less dark at the ends.
3. Claims break the text line (buttons do not wrap). Knit is noisy. "96" goes out of the screen. Fan covers the small text.
## Round 1 -> 2
1. Hero: black grooves and hard colour changes between threads; the reference has tinted grooves and calm colour groups. Pointer ripple makes teeth in the blue ribbon.
2. Hero: no thread follows the pointer. Added a pink thread that goes over and under the ribbons.
3. Weave: too much contrast in each strand, stretched strands behind the headline. Knit chart is not clear.
## Round 2 -> 3
1. Hero: the pointer thread changed its depth inside a ribbon, thus it had cut ends. Fix: one constant depth between the layers; it goes under the top ribbons and over all others.
2. Knit: stitches look like square petals. Fix: capsule shape with round ends and more slant.
3. 390 px: "10 min" too wide, seam goes through the text of "Pull any thread", falling labels cover the counter.
## Round 3 -> 4 (after the contrast test: 10 of 61 checks failed)
1. Hero headline: 20 % of the pixels behind it were below 4.5:1 at 1440 px. The dark side now follows the text box.
2. Weave headline and text: 5 to 11 % of the pixels below 4.5:1. The highlight in the dark side has an upper limit.
3. 768 px: strands too large, one label out of the screen, "10 min" too wide.
## Round 4 -> 5
1. Hero: the dark side lost its colour (5th percentile 6.1:1, the limit is 4.5:1). Red and yellow come back.
2. Proof: headline and cards did not fit in one screen. The headline is now one line.
3. Seam into the answer card had a sharp turn.
## After round 5: faults only
1. Speed: first use of CSS gradients made one frame of 260 to 510 ms. Fix: small SVG patterns. Integrated GPU: faster quality control, cards and facts draw in turns.
2. Footer canvas is taller, so the loose threads are not cut off. Seam at 768 px and 390 px does not cross text.
3. New seam from the hero to the rope in section 2, at the left edge.
