# Brief for one painter agent (tag SHOWCASE-15-ARTWALK)
You paint ONE style of a real-time walk (three.js, WebGL2). Root: C:/Users/YOU/Downloads/opus_5.6_20_use_cases_sahand/builds/15-art-history-walk
You may change ONE file: `src/styles/<yours>.js`. Do not change shared files (kit.js, world.js, glsl.js, main.js, layout.js, dog.js). If a shared file has a fault, write it in your final answer.
Read first: your style file, `src/glsl.js` (shared GLSL, `AA(x)`, `#rrggbb` colours in shaders), `src/kit.js` (builders for objects), `src/layout.js` (places), and the render part of `src/world.js` if you need it.
How a style works: `build(g,K)` makes the geometry, `surf()` gives the colour of a surface point, `sky()` the sky, `paint()` the full-screen painter pass, `dab()` + `stroke()` the brush marks (point and tene only), `gate()` the gate in front of this world, `letter()` + `cap()` the title.
## Look at your work
`node build.mjs page_<yours>.html && node tools/shot.mjs <yours>_r1 "K:4,K:15,K:33" 1920 1080 page_<yours>.html only`  (K = your style number). Pictures: `shots/<yours>_r1/0.jpg 1.jpg 2.jpg sheet.jpg`. These 3 positions are fixed for all rounds. More views when needed: `K:s:yaw:pitch`. For the dog near: `K:15:0:-0.25`. Gate of your style from the world before it: `K-1:30` without `only`.
The script waits for a free place on the GPU, so do not start more than one at the same time. Never kill a process. Headless Chrome only. No downloads, no network, no paid service, no git.
## Work: 4 rounds
1. Make the 3 pictures. 2. Get the critic: start a NEW read-only agent with the Agent tool (subagent_type "reviewer") for each round. Give it only: the 3 picture paths, the reference path (if there is one), the principles of the style, and the order "Give the three largest faults compared with the reference and with a real painting of this style. Say where in the picture. Do not change files." Put the tag SHOWCASE-15-ARTWALK in its prompt. If you have no Agent tool, act as the critic yourself and say so. 3. Correct the three faults, largest first. 4. Next round with new pictures (r2, r3, r4). Do one last picture set `<yours>_final` after round 4.
Goal: it must look like a painting of the style, not like a normal 3D scene with a filter. Composition, silhouettes, big shapes and values first; then marks; then detail. Remove things that look like computer graphics (perfect spheres, hard box edges, flat empty areas, repeating patterns).
Rules: marks must be fixed to surfaces (world position, uv, or direction in the sky), never to the screen, except thin paper grain or canvas weave. Everything original: use only general principles of the style, no copy of one work, no brand, no real person. Text in pictures is invented.
Speed: the target is 1920x1080 at 45 frames/s or more on an RTX 3050 laptop with two worlds visible at a gate. Do not add heavy loops. Dab styles: at most 1,700,000 dabs in the world (the shot script prints the numbers).
Shader errors are printed by the shot script: correct them. Remove your `page_*.html` at the end.
Work about 25 to 35 minutes. Look at `sheet.jpg` first, and at a full picture only when you need detail.
## Final answer (max 200 words)
For each round: the three faults (short) and what you changed. Say who the critic was (separate agent or you). Then the faults that remain. No report files.
