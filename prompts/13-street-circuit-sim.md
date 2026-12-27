Build a formula race car simulator in the browser with two street circuits: a harbour city by day and a tropical city at night. Make visuals look better than a normal web demo: the target is a TV broadcast.

REFERENCE FRAMES (look at each one before you start)
- shots/13-a.jpg: harbour circuit with yachts, a full grandstand and two cars
- shots/13-b.jpg: cockpit view with halo, steering wheel display and timing board
- shots/13-c.jpg: cockpit at night behind another car
- shots/13-d.jpg: two cars side by side under floodlights

WHAT TO BUILD (in this order)
1. The circuits. Get building outlines and heights from OpenStreetMap (ODbL, credit it) and free elevation data. Bake them into a compact file. Generate facades with real depth near the track, balconies and roofs. Add barriers, fences, kerbs, grandstands with instanced people, yachts, palm trees. Night circuit: treat the row of floodlights as one long line light for the ground and the paint reflections.
2. The car. An original single-seat car: monocoque, halo, front and rear wing, floor, open wheels with suspension arms, driver helmet, gloves and a steering wheel with a live display. About 120,000 triangles for my car, and three levels for opponents (70,000 / 20,000 / 5,000). Join parts by material to keep a car below 6 draw calls.
3. Physics at 240 Hz or more. Tyre model with combined slip, load transfer, downforce and drag with the square of the speed, rear drive with 8 gears, brake balance, kerbs, slipstream. Write tests: 0-100 km/h, top speed, braking distance from 300 km/h, lateral g at 100 and 250 km/h. Give a source for each target value.
4. Damage. Front wing, rear wing, wheels and suspension break by impact energy and change the handling.
5. Seven opponents that follow a racing line, brake at the right point, overtake and avoid contact.
6. Broadcast graphics: timing board, sectors, map, gear, speed, tyre state. Camera: cockpit, nose, chase, trackside. Sound of the engine, wind and tyres from Web Audio.

Input: keyboard with smoothed steering, and gamepad.
Use invented teams, drivers, sponsors and circuit names. The reference uses real ones; do not copy them.
ORGANIZE THE WORK: one agent plans and checks. Builders own one part each (circuit, car, physics, opponents, interface). A reviewer who may not change the code drives the car with simulated input and reports numbers. Do not accept "it works" from the builder of the part.
You can read the public description at github.com/floroz/formula-1-simulator for the method. It has no licence for reuse, so write your own code and use no files from it.

TECHNICAL RULES
- three.js on WebGL2 with custom shaders. Install three and esbuild with npm. Bundle everything into ONE file, `index.html`, that opens with a double click and needs no network. If the file is larger than 40 MB, use a folder and a local server instead.
- Make every model, texture and sound in code. The only downloaded data is the map and elevation data. Synthesize the sound with Web Audio.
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
