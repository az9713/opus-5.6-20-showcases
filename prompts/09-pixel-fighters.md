Build a pixel-art action game prototype in the browser with three fighters and very fluid combat animation. Make visuals look better than a normal web demo.

REFERENCE FRAMES (look at each one before you start)
- shots/09-a.jpg: dancer with fans does a spinning kick next to cherry trees
- shots/09-b.jpg: gunslinger on a stone star plaza
- shots/09-c.jpg: effect frame: a burst ring around a hit enemy
- shots/09-d.jpg: rogue with a purple magic wheel, poison attack

METHOD (this is what makes the animation fluid)
1. Build each fighter as a small 3D rig: about 20 bones, simple coloured parts for head, hair, torso, arms, legs, cloth and weapon.
2. Render the rig with an orthographic camera into a small buffer (about 96x96 pixels per fighter). Quantize to a fixed palette of 24 colours, add a dark outline of one pixel, and snap to the pixel grid. So the result looks like hand-made sprites, but each new move needs only new bone keys.
3. Animate with key poses at 60 frames per second, shown at 12 to 24 steps per second. Each attack has anticipation, a smear frame, hit stop of 4 to 6 frames, follow-through and recovery. Hair, sleeves and cape follow with springs.

WHAT TO BUILD (in this order)
1. The dancer: fan slashes, whirlwind kick, back flip. The rogue: dagger combo, shadow dash, poison bloom. The gunslinger: snipe, somersault shot, two-gun burst. Each fighter has idle, run, dodge, hurt and 6 attacks.
2. Combat: input buffer, cancel windows, hit boxes (H key shows them), knockback, screen shake, slow motion for the last hit.
3. Effects in the same pixel style: slash arcs, sparks, petals, shadow ink, magic circles.
4. Enemies: a cactus-like plant in a clay pot with two sword leaves, and small white cloud creatures.
5. Two arenas: a meadow with a path, cherry trees and a golden bell; a round stone plaza with a gold compass star. Dithered shadows, a tilted top view.
6. A showcase mode that plays each move with its name at the lower left, and a slow-motion repeat.

Keys: WASD move, J attack, K strong attack, Space dodge, 1 to 3 fighter, P showcase.
Draw the scene at 640x360 and scale it with whole numbers. No blur on the pixels.

TECHNICAL RULES
- three.js on WebGL2 with custom shaders. Install three and esbuild with npm. Bundle everything into ONE file, `index.html`, that opens with a double click and needs no network.
- Make every mesh, texture and sound in code. No downloaded models, images or audio. Synthesize the sound with Web Audio.
- Use a seeded random generator, so that each run gives the same world.
- Target: 1920x1080 at 50 frames per second or more on an NVIDIA RTX 3050 Laptop GPU with 4 GB. Use instancing, levels of detail and an automatic resolution scale. Add a low / high switch on the L key.
- Before you judge the look or the speed, read UNMASKED_RENDERER_WEBGL. The string must name the NVIDIA GPU. SwiftShader and the integrated GPU give false results.
- Do not copy real brand names, logos, team liveries or real people. Invent original ones with the same visual role.
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Add `?shot=a` to `?shot=d`. Each one starts a fixed state with a fixed seed and a camera that copies the reference frame with the same letter. Set `window.__ready=true` after the state is stable.
2. Build in the order that the list above gives. The first items fill most of the picture, so give them the most work.
3. After each part, take screenshots of the shots with real Chrome. Look at each screenshot next to its reference frame. Write the three largest visual differences. Correct them.
4. Test every control with simulated input. Correct each console error.
5. Do at least 4 full compare rounds. Stop when a round gives no clear improvement, or after 8 rounds.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
