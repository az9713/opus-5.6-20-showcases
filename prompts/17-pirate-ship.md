Build a pirate ship that sails in a night storm with real ocean wave physics, in the browser, and make a 35-second film from it. Make visuals look better than a normal web demo: the target is a film.

REFERENCE FRAMES (look at each one before you start)
- shots/17-a.jpg: three-mast ship from the side, full moon behind clouds, lightning
- shots/17-b.jpg: close view of the bow in spray, warm lanterns
- shots/17-c.jpg: view from the helm along the deck
- shots/17-d.jpg: view from behind with the lit stern windows

WHAT TO BUILD (in this order)
1. The ocean: FFT waves (JONSWAP spectrum, choppy displacement) in three scales, computed on the GPU. Foam from the Jacobian that stays and fades, light through thin crests, reflection of the moon and lanterns, spray from the crests.
2. Ship physics: read the wave height at about 60 hull points. Buoyancy, drag and wind on the sails give heave, pitch and roll. The bow cuts through the waves with a bow wave, a wake, and water that runs off the deck. No scripted rocking.
3. The ship: planked hull with curved lines, gun ports, a stern gallery with lit windows, three masts, yards, square sails and a jib with wind shape and patches, full rigging with ratlines, helm, lanterns, anchor, a figurehead, a black flag. Wood with grain, wet shine and wear.
4. Weather: moon behind moving clouds, rain, mist, mountains with snow at the horizon, lightning that lights the scene for 2 to 3 frames.
5. Interactive mode: A / D steer, W / S set the sails, C changes the camera, 1 to 3 sets the sea state.
6. Film mode: 6 shots of about 6 seconds: side view, bow, helm, top view, stern, front view. Use fixed time steps, save the frames with real Chrome, and join them with ffmpeg.
The creator rendered the reference on a cloud computer without a graphics card, in about 42 minutes. You have an RTX 3050, so use more wave detail, more foam and better antialiasing than the reference.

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
