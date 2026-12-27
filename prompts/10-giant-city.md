Build a first-person browser game in which I am a giant in a modern city. Make visuals look better than a normal web demo: the target is a film frame.

REFERENCE FRAMES (look at each one before you start)
- shots/10-a.jpg: view down an avenue from 60 m height, open hand, police helicopter and a thrown taxi
- shots/10-b.jpg: a fist breaks the glass wall of an office floor
- shots/10-c.jpg: a bus explodes against a brick building
- shots/10-d.jpg: the hand holds a police helicopter by its tail

WHAT TO BUILD (in this order)
1. The city. An avenue between towers of brick, limestone and glass, seen from about 60 m. Windows with real depth and interior rooms (interior mapping), cornices, painted wall advertisements with invented names, roof tanks, trees, crosswalks. Haze that gives the scale. Bright midday sun with soft shadows.
2. My hands and arms: continuous skinned hands in a dark knitted sleeve, with skin pores, nails and finger bones. Poses: open, reach, pinch, grip, fist. The fingers close until they touch the object.
3. Life: taxis, cars, buses, vans and police cars in lanes with traffic lights, small people who run away, police helicopters with a rotor and a search light.
4. Destruction: glass panels break into pieces and show an office with desks and people inside. Brick walls get holes from a pre-cut grid, with bricks, dust and burn marks. Vehicles bend, burn and explode. Smoke columns stay for minutes.
5. Physics: rigid bodies with a small own solver or cannon-es. Limit active pieces to about 400, then freeze them.

GAMEPLAY
- WASD walks with heavy, slow steps that shake the camera and the cars. The mouse looks. Look down to see my shoes in the street.
- Left mouse button: punch, or grab the object at the aim point. Hold and move to swing it. Release to throw it. Right mouse button: use the second hand. Space: stamp.
- I can catch helicopters in the air. The police send more when the damage increases.
- Sound: footsteps, glass, sirens, rotors, explosions, city noise.
Remark: the creator said that the hands needed more work. So hands are your chance to be better than the reference.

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
