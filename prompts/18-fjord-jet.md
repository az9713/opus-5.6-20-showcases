Build an interactive 3D flight scene in the browser: a blue and gold jet flies through a fjord. Make visuals look better than a normal web demo.

REFERENCE FRAMES (look at each one before you start)
- shots/18-a.jpg: the jet banks beside a rock wall over turquoise water, vapour trails
- shots/18-b.jpg: flight through a stone arch above the water
- shots/18-c.jpg: side view close to the water in front of a pine forest
- shots/18-d.jpg: very low pass with spray and a mirror image in the water

WHAT TO BUILD (in this order)
1. The fjord: turquoise water with reflection and depth colour, steep rock walls with vertical cracks, tall rock towers, a stone arch, a waterfall, pine forests, boulders at the shore, snow on the mountains, layers of cloud. Warm morning light with a violet sky.
2. The jet: an original twin-tail design with smooth body, glass canopy, pilot with helmet, panel lines, blue, white and gold paint. Moving control surfaces, engine nozzles with purple-blue flame and heat haze.
3. Flight: arcade controls with roll, pitch and speed, smooth camera with lag, vapour trails from the wing tips in hard turns, spray and a wave when I fly low, soft collision that pushes me away from the ground.
4. The frame story: the scene starts inside the lens of an old camera on a wooden desk. The camera view goes through the lens into the fjord. Press P to take a photo. At the end, three printed photos of my flight lie on the desk.
5. An automatic flight along a spline with 6 camera positions, for people who do not touch the controls.

Keys: WASD or arrows fly, Shift boost, C camera, P photo.
COST LIMIT: the creator reported 23 minutes and $4.44. Finish a complete first version early. Then use the remaining rounds only for the water, the rock and the jet.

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
5. Do 3 full compare rounds, then stop.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
