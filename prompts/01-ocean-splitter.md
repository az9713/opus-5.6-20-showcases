Build a first-person browser game in which I split the ocean with my bare hands. Make visuals look better than a normal web demo: the target is the look of the reference frames.

REFERENCE FRAMES (look at each one before you write code)
- shots/01-a.jpg: both hands open a round tunnel through the sea to a bright sky
- shots/01-b.jpg: a humpback whale floats in a lifted water bubble between the hands
- shots/01-c.jpg: a water tornado rises in front of the hands, shipwreck at the right
- shots/01-d.jpg: a giant tentacle comes out of the water wall above the shipwreck
- shots/01-e.jpg: the player surfs along the top of a water wall
- shots/01-f.jpg: the sea is closed, the player swims underwater

WHAT I SEE IN THE FRAMES (match these)
1. Two water walls, about 40 m high, with a canyon between them. The walls are translucent: turquoise where sunlight passes through the top, deep blue at the base. Thin vertical streaks of water run down the face. White foam breaks at the crest and at the foot. Fish schools and a whale swim inside the walls.
2. A gap of very bright cream and violet clouds above the canyon. Light bloom at the crest edges.
3. A seabed of rippled wet sand with thin moving water, coral, anemones, barnacled boulders, a chain, broken stone columns, a whale rib cage that forms an arch, and a three-mast shipwreck with torn sails.
4. Two realistic wet forearms and hands, always in view. Skin has veins, knuckles, nails and wet highlights. Each wrist has a bronze bracelet with turquoise inlay. Ribbons of water spiral around the forearms when a power is active. Fingers bend with each power.

GAMEPLAY
- WASD moves, the mouse looks, Space jumps, Shift runs.
- Hold the left mouse button: the hands push apart and the sea opens along the view direction. The opening grows while I hold the button. Release: the walls stay, then slowly lean in.
- Hold the right mouse button on a whale: lift it in a water bubble. Release: throw it. It lands with a large splash.
- Q: a water tornado at the aim point. It pulls loose objects up.
- E: clap the hands. The walls crash together, and the game changes to underwater swimming.
- Run into a wall and hold Shift: surf along the wall, with a camera roll and spray.
- After some time near the shipwreck, the tentacle attacks from the wall.
- A short key list shows for 8 seconds at the start, then hides. No score, no menus.

TECHNICAL RULES
- three.js on WebGL2 with custom shaders. Install three and esbuild with npm. Bundle everything into ONE file, `index.html`, that opens with a double click and needs no network.
- Make every mesh, texture and sound in code. No downloaded models, images or audio. Synthesize the sound with Web Audio (roar, spray, whale call).
- Use one height and wall function for the water in JavaScript and in GLSL, so that the picture and the collisions agree.
- Render the water walls as real geometry: displaced sheets with refraction of a copy of the scene, absorption by depth, fresnel, flow-mapped streaks, foam masks, and thousands of instanced spray particles. Do not use a flat transparent plane.
- Model each hand as one continuous skinned surface, not as joined capsules. The hands fill a large part of each frame, so give them the most work after the water.
- Target: 1920x1080 at 50 frames per second or more on an NVIDIA RTX 3050 Laptop GPU with 4 GB. Add an automatic resolution scale and a low / high switch on the L key.
- Before you judge the look or the speed, read UNMASKED_RENDERER_WEBGL. The string must name the NVIDIA GPU. SwiftShader and the integrated GPU give false results.

- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

FAULTS OF THE FIRST BUILD (a build from an earlier version of this prompt had these faults; correct them early)
- The water walls looked like curtains: too many thin white vertical streaks and a crest like a comb. Use few streaks of different width, large calm areas of dark blue, and a thick crest that curls over.
- The round opening in frame a had a thin, smooth edge like glass. Give it a thick, broken curl of white foam, most of all at the right side.
- The shipwreck was too clean, complete and bright. Break the hull, cover the seabed with planks, chains and crates, and make frame d dark.
- The tornado was thin strips. Make one thick twisted body of water with foam inside.
- The whale had one teal tone. Give it a dark blue-grey back, a white belly and skin marks.
- The veins on the hands were too strong and the skin looked like wax. The bracelets were too thin.

WORK LOOP
1. Add `?shot=a` to `?shot=f`. Each one starts the game in a fixed state with a fixed seed and a camera that copies the reference frame with the same letter. Set `window.__ready=true` after the state is stable.
2. Build in this order: water walls and light, hands, seabed and props, creatures, powers, underwater state, sound.
3. After each part, take screenshots of the shots with real Chrome. Look at each screenshot next to its reference frame. Write the three largest visual differences. Correct them.
4. Test the game with simulated key and mouse input: open the sea, lift and throw the whale, make the tornado, close the sea, swim. Correct each console error.
5. Do at least 4 full compare rounds. Stop when a round gives no clear improvement, or after 8 rounds.

FINISH
Save the six final screenshots in `final/`. Write `REPORT.md`: the frame rate you measured, the GPU string, the number of compare rounds, and for each frame an honest list of what is still worse than the reference. Do not claim a match that the screenshots do not show.
