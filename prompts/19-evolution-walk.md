Make a 58-second film: one figure walks from left to right without a stop, through 6 million years of human evolution. Make visuals look better than a normal web animation: the target is a silhouette art film.

REFERENCE FRAMES (look at each one before you start)
- shots/19-a.jpg: an ape walks on four limbs in a misty green forest
- shots/19-b.jpg: a human with a torch passes a cave wall with paintings
- shots/19-c.jpg: an ice age hunter with a spear, mammoths in the snow
- shots/19-d.jpg: a person with a bag in a rainy city at night

ONE CONTINUOUS SHOT. The figure stays near the centre. The camera moves with it. The world scrolls in 6 to 8 depth layers. No cuts and no fades: each period grows into the next one, for example the last tree of the forest is the first tree of the savanna.

PERIODS (about 5 seconds each)
1. Forest, 6 million years ago: walks on knuckles.
2. Forest edge to savanna: rises, first steps on two legs, bent knees.
3. Savanna at sunset: upright and slim, long arms.
4. Rock shelter: hits stones, sparks fly, first fire.
5. Cave wall with paintings, torch in the hand.
6. Ice age: fur clothes, spear, mammoths, snow storm.
7. First fields: hat, sickle, wheat, river, sailing boats.
8. First cities: columns, pyramid shapes, palms.
9. Industry: iron bridge, gas lamps, smoke.
10. City at night: rain, cars, lit windows, bag in the hand.
11. Launch site: astronaut suit, rocket.
12. Space: the walk continues above the blue edge of the Earth.

WHAT MAKES IT GOOD (work in this order)
1. The walk. One skeleton with parameters for body height, arm length, spine angle, knee angle, foot shape and step length. The parameters move slowly from period to period. The feet must not slide. Build and check the walk on an empty background first.
2. The silhouette: one skinned body with fur, hair, cloth or suit as real geometry at the edge, and rim light from the sun behind.
3. Light and colour for each period: green mist, orange dusk, blue snow, gold river, violet city, black space. Fog between the layers, light rays, bloom, grain.
4. Foreground objects out of focus that pass the camera and hide the changes.
SCIENCE: this is an artistic simplification. Human evolution is a branching tree, not one line. Put this sentence in the final credits, and use a small text for each period with a date range that you can support with a source.
Sound: footsteps for each ground, wind, fire, rain, city noise, and one melody that gets more instruments.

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
