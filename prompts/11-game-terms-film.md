Make a 3-minute film that teaches 10 game graphics terms with one dark fantasy boss scene. Make visuals look better than a normal web demo: the target is a console game.

REFERENCE FRAMES (look at each one before you start)
- shots/11-a.jpg: split screen: volumetric fog off and on, with a term label
- shots/11-b.jpg: skeletal rig term, the boss bends over the small knight
- shots/11-c.jpg: textures term, close-up of the cracked mask face
- shots/11-d.jpg: hitboxes term, wide shot with fire bowls

TERMS (about 16 seconds each): volumetric fog, ambient occlusion, depth of field, polygon mesh, skeletal rig, textures, particles, hitboxes, cloth simulation, color grading.

THE SCENE (build in this order)
1. The boss: a tall mother figure in torn black robes, a pale cracked mask face with dark tears, antler branches with hanging fire bowls, long bark-like hands, a giant wrapped shovel as weapon. Original name and design.
2. The place: a night swamp with giant roots that form an arch, red leaf trees, puddles that reflect fire, candles, broken stone ruins, a cloudy moon.
3. A small knight with a red cape and a long sword.
4. Light: warm fire against a cold blue night, fog, embers.

EACH TERM HAS THE SAME FORM
1. The scene plays for 3 seconds as a real boss fight.
2. The time stops. A label appears: "Term 3 of 10", the term in a cyan box, and one plain sentence of up to 9 words.
3. A slider moves over the picture: effect off on the left, on on the right. For mesh, rig and hitboxes, show the real wireframe, bones and boxes of the scene. Do not draw a fake overlay.
4. One line says how the scene uses it, with a real number from the code, for example the particle count.

The scene must really use each technique, so that the off / on comparison is true.
Sound: synthesized ambience, impacts and a low drone. Use no voice; captions carry the text. (The creator used fal, a paid service. This version uses code only. If you think that a paid tool is necessary for quality, ask me first.)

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
