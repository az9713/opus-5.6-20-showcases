# Skein, thread website: report

Result: `index.html` (one file, 125318 bytes, no network request). Open it with a double click.

Thanks: the design idea, the order of the sections and three headlines come from the website "Ravel" by [@tobiadonadon_](https://x.com/tobiadonadon_/status/2135435197394899397). See `attributions.html`, section 7.
Source: `src/`. Build: `node build.mjs`. Compare rounds: 5. Notes for each round: `NOTES.md`.
Pictures: `final/compare-ab.jpg` and `final/compare-cd.jpg` (reference above, build below), `final/8-positions-1440.jpg`, `-768`, `-390`, `-2560`.

## Frame rate
Conditions: 1920x1080, hidden Chrome, screen rate 144 Hz. The script scrolls through the full page in 30 s. The page controls its own drawing resolution ("quality", 1.0 to 0.55).

| GPU | Average fps in the scroll | Slowest tenth of the page | 95 % frame time | 99 % frame time | Longest frame | Quality at the end |
|---|---|---|---|---|---|---|
| NVIDIA RTX 3050 Laptop | 141.9 | 136 fps | 8.9 ms | 11.8 ms | 120 ms | 1.0 |
| Intel UHD Graphics (integrated) | 97.4 | 55 fps | 22.2 ms | 36.9 ms | 97 ms | 0.55 |

- Hero at rest, after 4 s: 140 fps on NVIDIA, 64 fps on Intel at quality 0.58.
- Requirement "60 fps on integrated graphics": not fully met. Nine of ten page parts have an average above 60 fps, with the quality reduced to 0.55. The part with the knitted cloth and the four cards has 55 fps (59 fps in the run before). 101 of 2923 frames took more than 25 ms.
- On Intel at quality 0.55, the threads in the large pictures are less sharp.
- NVIDIA without the screen limit, quality 1.0, before the last small changes: hero 175 fps, fan 214, falling lines 229, weave 238, knit 218, footer name 234.

GPU strings:
- `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- `ANGLE (Intel, Intel(R) UHD Graphics (0x000046A3) Direct3D11 vs_5_0 ps_5_0, D3D11)`

## Tests: 61 of 61 passed (`node tools/test.mjs`, simulated input, hidden Chrome)
- Puzzle: the steps appear, the answer appears, arrow keys and click change the puzzle.
- Counter: 96, 60, 2, 1. Each cut label has a reason.
- Slider: arrow keys, End key, pointer drag, preset button. The weave density changes with the value.
- Claims: pointer on each of the 4 claims, and the Tab key with a visible focus line.
- Navigation: all 5 links go to their section. The menu at 390 px opens, and Esc closes it.
- Footer: the name dissolves, and comes back in less than 6 s.
- Reduced motion: the hero does not move, the answer is there immediately, the counter shows 96 and 1.
- No sideways scroll at 390, 768, 1440 and 2560 px. No console error. Requests: only the file and `data:`.
- Contrast on moving thread: the pixels behind each line of text were read. Limit of the test: the 5th percentile must be 4.5:1 or more. Lowest value: 5.5:1 (knit headline, 1440 px). Behind the knit headline, 3.8 % to 4.9 % of the pixels are below 4.5:1 (dark gaps between stitches). Behind the hero and weave text, 0.0 % to 0.1 %. Lowest value of all other text: 6.15:1.

Limits: The effect of the pointer on the hero has pictures, but no test. A tap on a claim at 390 px was not tested. Firefox, Safari, a touch screen and a screen reader were not tested. The contrast test sees one moment of the hero movement.

## Choices that were open
- Font: Bricolage Grotesque was on this disk already (OFL licence in `src/`). No download. The weight 500 is calculated from the 400 and 700 files (`tools/font.py`).
- Puzzle: two jugs (5 and 3 litres), not the two ropes of the reference. "Start with the 5" needs 6 steps and "start with the 3" needs 8 steps, so the counter 2, then 1, is true.
- Source document: an invented heat pump warranty, not the lease of the reference.
- No "Sound" button: the prompt does not ask for one.
- The seam from the hero to section 2 is at the left edge. While section 2 stays fixed, this seam moves up and out of the screen.
- The prompt asks for a coloured thread for each fact. The thread goes behind one sign and in front of the next.
- The dark area behind the white headlines is larger than in the reference, because of the 4.5:1 rule.
- `Facts` replaces `Notes` and `Build` in the navigation bar.

## What is still worse than the reference
No frame is a match.
- **a (hero):** The reference is lighter and has more colour behind the headline; here the lower left half is dark green and olive. The reference has more layers of small crossing bands with fine lines; here there are 14 ribbons, and most are wide. The small text needs a dark box; in the reference it is directly on the threads. The thread that follows the pointer looks grey in the dark area.
- **b (fan):** The reference curves are smoother; here the threads have small waves and noise near the rope. The lines at the right are closer together, so single lines are less clear. The frayed line ends at the right edge are not visible when the fan is fully open.
- **c (weave):** The reference strands are longer, more regular and have finer fibre. Here the strands are shorter, their edges are darker, and at the left some strands stretch and lose their weave. The dark area is larger. The coral threads are hidden more often and look like short pieces.
- **d (claims):** The threads for claims 1 and 2 cross; in the reference no thread crosses. The two lower threads are almost flat. The yellow row is one line high and less strong. The page has more items (seam, twist in the thread), so it is less calm than the reference.
- **Own sections, no reference:** The string-art drawing for Code looks more like an eye than like two brackets. At 768 px, the answer card has a large empty area, and two labels in the fan touch.

## Not done
- 60 fps in each part of the page on the integrated GPU (see above).
- No check by a person in a visible window.
- Section 2 has labels for 6 of the 96 lines, not for more.

## Time and cost
Time from start to report: 200 minutes on the clock. About 130 minutes of that was a pause between two commands, with no work. Cost at API prices, up to this report: $13.61 (with 2 advisor calls).
