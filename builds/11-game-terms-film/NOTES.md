# Notes: showcase 11, "10 game graphics terms"

## Shot list

Film: 180 s, 30 frames/s, 5,400 frames. Each term has 16 s: 3 s of fight, time stops, label from 0.1 to 0.7 s after the stop, slider from 4.5 s to 15.1 s, fight continues at 15.4 s.

| Shot | Start to end (s) | Fight action | What the slider shows |
|---|---|---|---|
| 0 | 0 to 8 | The knight goes to the boss. Title. | none |
| 1 Volumetric fog | 8 to 24 | Wide view of the place | fog off / on |
| 2 Ambient occlusion | 24 to 40 | The shovel hits the ground near the knight | occlusion off / on |
| 3 Depth of field | 40 to 56 | The boss reaches for the knight | lens blur off / on |
| 4 Polygon mesh | 56 to 72 | The boss bends over the camera | picture / triangles of the real mesh |
| 5 Skeletal rig | 72 to 88 | The boss lifts the shovel | picture / real bones |
| 6 Textures | 88 to 104 | Close view of the mask | painted maps off / on |
| 7 Particles | 104 to 120 | The shovel drags over stone and makes sparks | particles off / on |
| 8 Hitboxes | 120 to 136 | Slam, the knight cuts the robe | picture / shapes of the hit test |
| 9 Cloth simulation | 136 to 152 | The boss swings, the knight jumps | stiff cloth / simulated cloth |
| 10 Color grading | 152 to 168 | Wide view, the boss stands up | grade off / on |
| 11 | 168 to 180 | The 10 techniques come on one after the other, then the last hit | none |

Grey-box contact sheet: `shots/grey-box.jpg` (one picture each 4 s; textures, particles, lens blur and grade off, fog 0.3).

## Compare rounds

Each round compares four stills with `shots/11-a.jpg` to `11-d.jpg` of the task (film times 19.6, 77.0, 93.1 and 122.95 s). The three largest differences are in each line.

1. (1) Fire light too strong and orange. (2) Boss upright and narrow; the reference boss bends and is wide. (3) Bark and leaves too saturated. Changed: light values, pose and mantle, paint colours.
2. (1) Boss not bent when seen from the front. (2) Blue of the night too saturated. (3) Mask flat, cracks too large. Changed: spine curves, sky colours, mask profile and crack scale.
3. (1) Whole picture yellow-orange. (2) Robe without folds. (3) Bark smooth, roots look like tubes; pieces of cloth cover the mask. Changed: fire colour, pleats in the robe, ridges in the bark, cloth pieces moved.
4. (1) Ground yellow-green; the reference is red-brown. (2) Sky flat and bright. (3) Occlusion hardly visible; knight behind the label in shot 3. Changed: ground paint, cloud contrast, occlusion radius, cameras.
5. (1) Shadows too neutral; the reference has red-brown shadows. (2) Water reflections small. (3) Drag of shot 7 not visible. Changed: grade, one larger pool, shot 7 timing.
6. (1) Few sparks at the stop of shot 7. (2) Knight outside the picture in shot 7. (3) Large cloth pieces cover the face in the "Bare shape" side of shot 6 and grass covers the first seconds. Changed: spark start time (sparks were in the wrong shot clock), camera and knight path, mantle and grass positions.
7. (1) Mask orange and flat; the reference is grey with a dark hood. (2) Flames too white. (3) Whole picture brighter than the reference. Changed: less fire light in shot 6, main light from the side, darker hood, flame colours, exposure 1.55 to 1.45.
8. (1) Fight of shot 10 almost without movement; the reference pictures show attacks. (2) Occlusion on and off looked almost equal at 1920x1080 (the reference has dark contact areas). (3) Mask triangles so dense that the mask was one white area. Changed: the boss lifts the shovel and the knight runs in shot 10, stronger occlusion, 84 x 106 instead of 108 x 136 mask cells.

Draft: 640x360, 5,400 frames, 7.2 minutes. One frame for each second was examined as one contact sheet, and the largest frame-to-frame changes were examined with `tools/pops.py`: cuts, impacts and the switch steps of the last shot. No other jump was found.
