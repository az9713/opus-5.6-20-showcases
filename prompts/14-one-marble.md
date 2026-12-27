Make a 42-second motion design film with the title "One marble. A thousand miracles." One glass marble starts a chain reaction of beautiful mechanisms. Make visuals look better than a normal 3D render: the target is a luxury brand film.

REFERENCE FRAMES (look at each one before you start)
- shots/14-a.jpg: glass marble with coloured threads inside on cream paper with gold letters
- shots/14-b.jpg: spiral of thousands of coloured dominoes that fall in a wave
- shots/14-c.jpg: a prism in the centre sends a light spectrum to a ring of mirrors
- shots/14-d.jpg: the marble falls through a tunnel of coloured glass blades

CHAIN (each step causes the next; the marble is always the hero)
1. 0-4 s: the marble rolls over the gold title on cream paper. Other marbles are in the background.
2. 4-9 s: it runs on a red and gold rail between large turning gears in red, blue, green and yellow.
3. 9-16 s: it hits the first domino. About 4,000 dominoes in circles fall in a wave. The falling pieces show a flower pattern.
4. 16-21 s: the last domino turns a prism into a white beam. The room gets dark. The spectrum goes to a ring of small mirrors.
5. 21-25 s: the marble falls through a spiral of coloured glass blades.
6. 25-30 s: it falls into a glass sphere with liquid. The colours mix like ink.
7. 30-37 s: hanging balls swing in waves over a field of small magnets that turn to follow them. A net of coloured beads becomes a wave.
8. 37-42 s: the camera pulls back: all mechanisms are inside the marble from the start. It stops at the title. The film is a loop.

WHAT MAKES IT LOOK EXPENSIVE (work in this order)
1. Glass: true refraction, coloured thread structure inside, caustics on the paper. Cycles with light paths high enough for glass (transmission 12), shadow caustics on.
2. Colour discipline: cream background, gold metal, and only red, blue, green and yellow. No other colours except in the spectrum shot.
3. Motion: physically correct timing, strong ease at camera moves, each cut on an action of the marble.
4. Dominoes: calculate the fall wave in code and bake it. Do not simulate 4,000 rigid bodies.
5. Sound: each impact has a tuned note of one scale, so that the chain plays a melody. Synthesize it in Python from the same event times.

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
