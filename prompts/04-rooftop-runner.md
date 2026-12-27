Build a photorealistic endless-runner game in the browser: a runner in a red hoodie runs on the roofs of moving subway trains through a city in autumn. Make visuals look better than a normal web demo: the target is a film frame.

REFERENCE FRAMES (look at each one before you start)
- shots/04-a.jpg: elevated track between brick houses with fire escapes, wet train roofs, low sun
- shots/04-b.jpg: inside an arched steel tunnel station with rows of lamps
- shots/04-c.jpg: suspension bridge with stone towers and blue steel side beams
- shots/04-d.jpg: a square with giant video billboards, the runner jumps over a barrier

WHAT I SEE IN THE FRAMES (build in this order)
1. Stainless steel train roofs with long ribs, vents and seams. They are wet and reflect the sky, the houses and the billboards. The roofs fill the lower half of each frame.
2. Light: low golden sun, blue sky with orange clouds, haze that hides the end of the street, long shadows, bloom, a film colour grade, radial motion blur at the picture edges.
3. City sections that follow each other: brick houses with fire escapes and laundry; an avenue with taxis, buses and yellow trees; a tunnel station; a suspension bridge; a square with moving video billboards. Vary the houses with a facade generator that has real window depth.
4. The runner: one continuous skinned body with a cloth hoodie that moves, jeans and sneakers. Animations: run, jump with open arms, slide, land, stumble, change of lane. Blend them.
5. Trains on the side tracks with lit windows and destination signs, black and yellow barriers with red lamps, spinning gold coins.

GAMEPLAY
- Three lanes. Left / right arrows or A / D change the lane, Up or Space jumps, Down slides. Swipe works on touch screens.
- Jump the gaps between trains, slide under high barriers, jump over low barriers. A hit costs coins and gives a stumble.
- The speed increases slowly. The city sections repeat without a visible seam, so the run has no end.
- Only a coin counter is on the screen.
Use an original title. Do not use the name or the characters of an existing game.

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
