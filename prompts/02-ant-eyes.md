Make a 55-second photorealistic film that shows the world through the eyes of an ant. Make visuals look better than a normal 3D render: the target is macro photography.

REFERENCE FRAMES (look at each one before you start)
- shots/02-a.jpg: extreme close-up of a red ant face with hairs, mandibles and wet eye highlights
- shots/02-b.jpg: point of view in tall grass, the two antennae of the viewer in the foreground, another ant walks ahead
- shots/02-c.jpg: a red gummy bear in front of trees, covered with ants
- shots/02-d.jpg: the hive, a glowing red gummy piece in the dark

STORY (point of view of the ant; the two antennae are always in the lower corners, except in the close-ups)
1. 0-5 s: close-up of the ant face. The ant wakes in a nest of fibres, warm light.
2. 5-9 s: fast run up a soil tunnel to white daylight, strong motion blur.
3. 9-18 s: the grass forest at ant scale, backlit blades, dead leaf, moss, gravel. Follow the ant in front. Climb a dandelion stem to the white seed head against the sky.
4. 18-27 s: a red gummy bear, as large as a tower, stands on the pavement. Ants cut pieces from it.
5. 27-36 s: a human walks near, the shoe comes down, the ground shakes. A phone screen shows a post with the title "life from the eyes of an ant".
6. 36-46 s: dust, then rain. Water drops as large as the ant hit the ground. The colour goes to grey.
7. 46-55 s: the ant carries a glowing piece home through the dark nest to the larvae. End on the compound eye.

WHAT MAKES IT LOOK REAL (work in this order)
1. Scale: very shallow depth of field, a camera 3 mm above the ground, dust in the air, sun low behind the subject.
2. The ant: a true body with head, thorax, petiole, abdomen, six jointed legs and segmented antennae. Thousands of fine hairs with rim light. Micro bumps on the shell. Walk cycle with three legs on the ground at each time.
3. Subsurface light in the gummy bear, the larvae and the grass blades.
4. Gravel and soil from at least 30 different scanned-looking stone shapes, instanced, with size variation.

TECHNICAL RULES
- Blender 5.3, headless: `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P script.py`. Write Python scripts, one per asset, shot and render step. Keep a master script that builds everything again from zero.
- Make every model and material in code. You can use CC0 textures and HDRIs from Poly Haven or ambientCG. List each file that you download in `SOURCES.md`.
- Cycles with OptiX, adaptive sampling (noise threshold 0.02), OpenImageDenoise, persistent data, AgX view, motion blur, depth of field.
- The local GPU is an RTX 3050 Laptop with 4 GB. Keep each shot below 3.2 GB: use instances, cull objects outside the camera, and limit textures to 2K. Print the peak memory of each test render.
- Render to numbered PNG files with overwrite off. So a stopped render can continue at the next missing frame.
- Time 3 frames of each shot at final quality. Calculate the full render time and tell me the number before you start the full render.
- If the local time is more than 8 hours, prepare a Colab notebook for the free GPU: it installs the same Blender version, reads the .blend file from my Google Drive, renders the missing frames in blocks of 25, and writes them back to Drive. The free session can stop at any time, so each block must be able to continue.
- Do not copy real brand names, logos, team liveries or real people. Invent original ones with the same visual role.
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Write the shot list with frame numbers. Build a grey-box version, render it with the Workbench engine, and check the camera and the timing in a contact sheet.
2. Build each asset in its own file. Render a turntable of 4 views. Look at the views and correct the asset before you put it in a shot.
3. For each shot, render stills at 50% size. Look at them next to the reference frames. Write the three largest differences in light, material, scale and shape. Correct them.
4. Do at least 4 compare rounds for each shot. Then render a 480x270 draft of the full film, and look at one frame per second.
5. Render the final frames. Join them with ffmpeg: H.264, CRF 16, 30 frames per second.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
