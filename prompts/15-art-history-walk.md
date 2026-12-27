Build a real-time walk through art history. I walk with my dog on one path by the sea to a house. At each gate, the complete world changes to a different art style. Make visuals look better than a normal 3D scene: each style must look like a painting, not like a colour filter.

REFERENCE FRAMES (look at each one before you start)
- shots/15-a.jpg: pointillism: dots of pure colour, path, house on the hill, dog
- shots/15-b.jpg: Japanese woodblock print with a snow mountain and a red sun
- shots/15-c.jpg: op art: black and white stripes follow the terrain, comic gate ahead
- shots/15-d.jpg: art deco: gold fans, ocean liner, sun rays

SCOPE: the creator reported 10,078,573,751 tokens (cache included), 215 sub-agents, 14 h 20 min, and two $200 subscriptions plus a limit reset, for 56 styles. Build 6 styles first: pointillism, woodblock print, tenebrism, art deco, op art, Dada collage. Stop after these 6 and show me the result. Add more styles only when I say so.

THE WORLD (the same in each style): a path, a white house with a red roof on a hill, cypress and pine trees, a bay with a town, a mountain, a sun or moon, a golden dog that walks ahead, looks back and waits. A gate between two styles shows the next world through its opening.

WHAT TO BUILD (in this order)
1. The scene graph with semantic IDs (sky, water, path, wall, roof, leaf, dog, and so on), depth and normals in extra buffers.
2. One style at a time. Each style has its own geometry changes, brush model, palette, light rule and lettering for its name. Examples: pointillism puts each dot in world space, with two complementary colours side by side. Woodblock has flat areas, key lines, a colour gradient in the sky and paper grain. Op art draws stripes along the surface curvature. Dada uses cut paper with shadows and invented newspaper text.
3. The marks must be fixed to the surfaces, so that they do not slide or flicker when I walk. Test this with a video of 60 frames.
4. The gate: draw both worlds with a stencil and change the world when I go through.
5. The dog: walk, run, sit, look at me. The dog changes style too.
6. Short captions with a dry joke for each style, music for each period from a synthesizer.

ENGINE: Godot 4 (free) with GDScript and shaders, for Windows with Vulkan. If Godot is not installed, ask me before you download it.
SOURCES: study public-domain paintings (artist dead for more than 100 years) for palette and brush. For op art and other modern styles, use the general principles of the style, not a copy of one work. Write your own code; the original project does not permit reuse.
METHOD: for each style, one painter agent builds and one critic agent compares screenshots with the reference and gives the three largest faults. The critic does not change files.
Performance: 1920x1080 at 45 frames per second or more on an RTX 3050 Laptop GPU with 4 GB.
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Build the plain grey world first and walk through it. The composition must look like the references without any style.
2. For each style, do at least 4 rounds of painter and critic with screenshots from the same 3 camera positions.
3. Test the complete walk with simulated input and record a video.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
