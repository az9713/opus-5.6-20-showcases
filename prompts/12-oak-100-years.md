Make a 40-second film that shows 100 years in the life of one oak tree in one meadow. Make visuals look better than a normal 3D web scene: the target is a nature film.

REFERENCE FRAMES (look at each one before you start)
- shots/12-a.jpg: a green sprout comes out of an acorn on dark soil
- shots/12-b.jpg: the tree in a summer storm at night
- shots/12-c.jpg: the large tree in autumn with flying leaves
- shots/12-d.jpg: the bare tree in snow with a long blue shadow

TIMELINE
- 0-4 s: birds at dawn, an acorn falls on the soil. Year 0.
- 4-8 s: macro. The acorn opens, a root and a green sprout grow. Year 1.
- 8-14 s: a thin young tree through two fast autumns. Year 5 to 15.
- 14-20 s: a storm at night, rain, wind bends the crown, one branch breaks. Year 30.
- 20-27 s: golden summer. A rope swing hangs on a low branch, fireflies come out. Year 50.
- 27-32 s: autumn, orange leaves fly to the camera. Year 70.
- 32-36 s: snow, bare branches, blue light. Year 85.
- 36-40 s: spring. The great tree at sunrise. The camera goes down to the moss, where a new acorn lies. Year 100.
The same meadow, the same forest line and the same camera axis stay visible, so that only time changes. A small year number is at the lower left.

WHAT MAKES IT LOOK REAL (work in this order)
1. One growth model for the tree: space colonization for the branches, pipe model for the thickness, and an age parameter that moves without jumps. A branch from year 30 is at the same place in year 100. The broken branch leaves a scar.
2. Leaves: about 150,000 instanced oak leaves with the true lobed shape, light through the leaf, wind in three scales, and seasonal colour that differs per leaf. Avoid a crown that looks like green clouds.
3. Bark with deep cracks that become deeper with age, moss on the north side, roots at the base.
4. Grass as instanced blades near the camera, seasonal colour, snow cover that builds up on branches and ground.
5. Sky, sun and fog for each season, with soft changes between them.
Sound: wind, birds, thunder, crickets, and a slow piano or string line that you synthesize.

TECHNICAL RULES
- three.js on WebGL2 with custom shaders, bundled with esbuild. This is a film, not a game, so quality is more important than speed.
- The scene is a pure function of time. `window.seek(t)` draws the exact picture for second t. No Math.random and no clock in the render path.
- Render offline: a Node script with real Chrome calls `seek(frame/30)`, saves each frame as PNG, and skips the frames that already exist. So a stopped render can continue.
- Render each frame at 3840x2160 and scale it down to 1920x1080, or accumulate 16 jittered samples per frame. Use the same samples for motion blur and depth of field.
- Make every mesh, texture and sound in code. No downloaded models or images. Make the soundtrack as a WAV file with a script.
- Join the frames and the sound with ffmpeg: H.264, CRF 16, 30 frames per second.
- Read UNMASKED_RENDERER_WEBGL before the render. The string must name the NVIDIA GPU.
- Time 10 frames first. Calculate the full render time and tell me the number before you start the full render.
- Do not copy real brand names, logos, team liveries or real people. Invent original ones with the same visual role.
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Write the shot list with start and end seconds. Then build a grey-box version of the full film, and check the camera and the timing in a contact sheet.
2. Build the final look one shot at a time. For each shot, render 3 stills and look at them next to the reference frames. Write the three largest differences. Correct them.
3. Render a 640x360 draft of the full film. Look at a contact sheet with one frame per second. Look for pops, cuts through objects, and wrong continuity.
4. Do at least 4 compare rounds. Then render the final film.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
