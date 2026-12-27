Make a 16-second photorealistic food commercial in Blender: glossy chocolate glaze flows over a layer cake. Make visuals look better than a normal 3D render: the target is a real food camera with a 100 mm macro lens.

REFERENCE FRAMES (look at each one before you start)
- shots/07-a.jpg: glaze drips over two cream layers, one drop separates
- shots/07-b.jpg: wide shot, a hand with a spatula spreads the glaze
- shots/07-c.jpg: close-up of drips with nut pieces and window highlights
- shots/07-d.jpg: piped meringue peaks in front of an ice cream cone

SHOTS
1. 0-3 s: macro. The glaze goes over the edge and forms long drips on the pale mousse and sponge layers. One drop separates.
2. 3-6 s: a hand moves a spatula across the top. The glaze shows ridges that slowly become flat.
3. 6-9 s: side close-up, slow camera move, chopped nuts in the glaze.
4. 9-12 s: wide shot on a black wire rack. Glaze puddles on the tray below. A person in a white shirt and a dark green apron is out of focus.
5. 12-16 s: a piping bag makes white peaks. A waffle cone and dark chocolate balls with rose petals are near.

WHAT MAKES IT LOOK REAL (work in this order)
1. The glaze: a FLIP or viscous fluid simulation for the flow, then a remesh with smoothing. If the simulation does not give clean drips, model the drips with curves that grow, and use the simulation only for the top. Material: dark brown, IOR 1.45, coat, low subsurface, small bubbles, nut pieces under the surface.
2. Light: one large soft window at the left and behind, dark cards to give shape to the highlights, cool green-grey background, muted film colours.
3. The cake layers: crumbs, air holes, frost, a rough cut edge, slight colour change. No perfect cylinder.
4. Camera: 100 mm, f/2.8, focus moves, very small hand movement.
5. The hand: keep it out of focus or at the picture edge. A sharp, wrong hand destroys the shot.

NOTE: the creator of the reference wrote that Claude used real-world videos and Seedance (an AI video tool) together with Blender. So a code-only version can look less real than the reference, most of all in the hand and the fluid. Report this difference honestly. Do not hide it with blur.
Use sub-agents only for independent parts: glaze, cake, props and hand, light and camera, and one critic that only compares pictures.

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
