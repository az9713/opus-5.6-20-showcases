Build a space flight game in the browser. I start on a planet, fly through its atmosphere into space, and enter a black hole. Make visuals look better than a normal web demo: the target is a science-fiction film.

REFERENCE FRAMES (look at each one before you start)
- shots/06-a.jpg: lava planet from orbit, the black hole fills the sky above it, small ship with three engines
- shots/06-b.jpg: low autopilot flight over volcanic land, the disk rises over the horizon
- shots/06-c.jpg: flight through the glowing gas of the disk
- shots/06-d.jpg: inside the horizon: the light ring closes behind the ship and parts break off

WHAT TO BUILD (in this order)
1. The black hole. For each pixel, integrate the light path in the Schwarzschild metric (RK4 with adaptive steps). Show the shadow, the photon ring, the disk above and below the shadow, Doppler brightening on one side, gravitational red shift and a bent star field. The disk is a thin volume with turbulent streaks that turn with the Kepler speed.
2. The planet Nox. One planet from orbit to the ground without a loading screen: a quadtree terrain with camera-relative coordinates and a logarithmic depth buffer. Biomes: frozen lake, volcanic coast with lava cracks, canyon, rock arches, storm clouds, thin atmosphere with scattering.
3. The ship. A detailed craft with three engines, about 250 separate parts, blue exhaust with heat haze. Parts bend, glow and break off from heat and tide forces. The damage changes the flight.
4. Flight. Atmosphere drag and lift near the ground, orbital motion in space, boost, roll, autopilot to named places.
5. The fall. Time dilation shows as two clocks. After the horizon the sky closes to a ring, the ship breaks up, then a calm text explains what a distant observer sees.
6. Interface: thin white and amber text, speed left, height right, an altitude scale, a pause menu with places, sound levels and graphics quality.

Adapt the quality: trace the black hole at half resolution with temporal reprojection, and use a precomputed deflection table when the camera is far away.
Write a short physics note: what is exact, what is approximate, what is invented.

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
