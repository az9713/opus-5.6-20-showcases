Make a 100-second animated short film about a pelican who rides a bicycle along a pier. You write the story, the pictures, the music and the sound effects. Make visuals look better than a normal web animation: the target is a printed comic book that moves.

REFERENCE FRAMES (look at each one before you start)
- shots/20-a.jpg: title card: pier, lighthouse, striped beach huts, the pelican on a red bicycle
- shots/20-b.jpg: the pelican flies with the bicycle in front of a giant moon
- shots/20-c.jpg: close-up: the pelican swallows, comic word GULP
- shots/20-d.jpg: a cat in a yellow rain hat with a cup in a boat

STORY (no dialogue; short comic captions). Write your own version with this structure:
1. A happy ride on the pier on a bright day. The pelican carries something that is important to it.
2. An obstacle: the bridge is up. Sunset. The pelican thinks, goes back, and rides faster.
3. The jump: wings open, the bicycle flies in front of the full moon.
4. Something goes wrong in the air. A sailor cat in a boat sees it.
5. A soft landing, a small joke, a circle that closes on the face. Credits with comic panels, then a last joke after the credits.
Make the emotion clear without words. Write one page of story and a list of about 20 shots first.

THE LOOK (work in this order)
1. The pelican: a true pelican shape with a large yellow bill and pouch, white body, black wing tips, red striped scarf, sleepy eyes. It must fit on the bicycle: the feet turn the pedals, the wings hold the handlebar, the weight moves. The bicycle has a correct frame, chain, spokes and brakes.
2. Line art: dark blue ink lines with different thickness, from 3D models with inverted hulls, plus lines at creases. Two-tone flat shadows and a small colour palette for each time of day: turquoise day, orange sunset, blue night with a cream moon.
3. Backgrounds: wooden pier with planks and ropes, lighthouse, huts, flags, sea with simple shaped waves, layered comic clouds.
4. Acting: animate on 2s (12 poses per second) for the characters and on 1s for the camera. Use anticipation, overshoot, holds and blinks. The scarf and the pouch follow with springs.
5. Comic elements: caption boxes, sound words, speed lines, panels in the credits. Draw the letters in code or use a free comic font (OFL licence).
6. Music: a small waltz or shanty with accordion, clarinet, pizzicato and brush drums, synthesized in Python. The melody changes with the story. Sounds: chain, bell, gulls, waves, wings, gulp. Set each sound to its frame.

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
