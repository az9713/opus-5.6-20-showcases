Make a 30-second photorealistic film with six shots. In each shot, a household object as large as a mountain changes a real type of landscape. Make visuals look better than a normal 3D render: the target is aerial photography.

REFERENCE FRAMES (look at each one before you start)
- shots/03-a.jpg: a steam iron the size of a ship makes the rough sea flat, with a red fishing boat for scale
- shots/03-b.jpg: a sewing machine foot stitches a canyon closed with red thread
- shots/03-c.jpg: a vacuum cleaner head removes the cloud layer from an autumn valley with a village
- shots/03-d.jpg: a brass zipper opens a glacier and shows a green meadow

SHOTS (5 seconds each; the camera is an aircraft that moves slowly)
1. A chrome iron pushes over a dark storm sea. The water behind it is flat. Steam comes out at the edge. A small fishing boat gives the scale.
2. A winter valley with a cabin. A giant hand-held object pulls the snow away like a blanket, and the green summer valley is below. The snow folds like thick cloth.
3. A sewing machine foot and needle move along a desert canyon with a river. Each stitch pulls the two rims together with red rope. Dust and rocks fall.
4. A vacuum cleaner head sucks the fog out of an autumn valley. A village with a church becomes visible. Birds fly away.
5. A brass zipper opens a glacier. The ice breaks along the teeth. A meadow with streams is below. Small orange tents give the scale.
6. A burning match lights the sun on the horizon as if the sun is a gas burner with blue flames. The land changes from night to morning.

WHAT MAKES IT LOOK REAL (work in this order)
1. Scale cues: haze that increases with distance, tiny known objects (boat, cabin, tents, road), slow motion of the giant object, and small detail on the ground.
2. Terrain from real elevation data: use free public DEM tiles (Copernicus GLO-30 or USGS). Add erosion detail and scatter trees by slope and height.
3. Physics of the contact: solve the contact line between the object and the ground in each frame, and drive the dust, steam, broken ice and stitches from this line.
4. Product-quality models of the objects: bevelled edges, scratches, screws, reflections of the landscape in the metal.
Replace the brand plate on the iron with an invented name.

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
