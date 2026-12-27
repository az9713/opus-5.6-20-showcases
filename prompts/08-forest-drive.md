Build a photorealistic driving game in a Japanese forest that runs in the browser. Make visuals look better than a normal web demo.

REFERENCE FRAMES (look at each one before you start)
- shots/08-a.jpg: blue open sports car on a dirt lane between cedars, sun spots on the paint
- shots/08-b.jpg: bamboo grove with backlit leaves and leaf litter on the ground
- shots/08-c.jpg: night drive with red light trails and a guard rail
- shots/08-d.jpg: yellow car in dust and evening light

TARGET: the trailer frames were rendered offline in 4K with the engine of the game. The creator says that the game itself looks simpler while you drive. So deliver both: the game at 50 frames per second or more, and a photo mode that accumulates 64 samples for the frame quality of the references.

WHAT TO BUILD (in this order)
1. Forest light. Sunbeams between trees, light spots on the ground and on the car, a dark forest interior, bright lane. Use shadow cascades, ambient occlusion, a baked grid of sky visibility, volumetric air and light through leaves.
2. Plants. Model cedar, maple, bamboo and fern leaf by leaf in code. Photograph them into texture arrays (colour, normal, coverage) at the start. Use 3 levels of detail with cross fades. Aim for 16,000 trees and 25,000 ferns, instanced.
3. Ground. Dirt lane with wheel ruts, leaf litter as real instanced leaves near the camera, moss, stones, puddles.
4. The car. An original open two-seat sports car with smooth curved surfaces, clear coat paint, bronze spoke wheels, tyre tread, brown leather seats, thin red rear lights. Use a live reflection probe.
5. Driving. Tyre model with slip, suspension, drift, dust, leaves that fly up, tracks. Camera with speed effects.
6. Routes: cedar forest, maple lane, bamboo grove, wooden bridge, tea house. Weather: noon, golden evening, fog, rain, moonlit night.

Keys: WASD drive, Space handbrake, C camera, L lights, F photo mode, 1 to 5 weather.
You can study the method in github.com/Leonxlnx/komorebi (MIT licence). Read its README.md and docs/CONTRACT.md. Write your own code.

TECHNICAL RULES
- three.js on WebGL2 with custom shaders. Install three and esbuild with npm. Bundle everything into ONE file, `index.html`, that opens with a double click and needs no network.
- Make every mesh, texture and sound in code. No downloaded models, images or audio. Synthesize the sound with Web Audio.
- Use a seeded random generator, so that each run gives the same world.
- Target: 1920x1080 at 50 frames per second or more on an NVIDIA RTX 3050 Laptop GPU with 4 GB. Use instancing, levels of detail and an automatic resolution scale. Add a low / high switch in the pause menu.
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
