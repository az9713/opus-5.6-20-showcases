# Working notes, showcase 02

## Shot list (30 fps, 1,650 frames)
| Shot | Frames | Time | Picture | Reference |
|---|---|---|---|---|
| 1 | 0-149 | 0-5 s | Face close-up. The ant wakes in a fibre nest. No viewer antennae. | 02-a |
| 2 | 150-269 | 5-9 s | Run up the soil tunnel to white daylight, strong motion blur | none |
| 3a | 270-419 | 9-14 s | Grass forest, dead leaf, moss, gravel. The camera follows one ant. | 02-b |
| 3b | 420-539 | 14-18 s | Climb on the dandelion stem to the white seed head | none |
| 4a | 540-689 | 18-23 s | The red gummy bear stands like a tower on the pavement | 02-c |
| 4b | 690-809 | 23-27 s | Ants cut pieces. One piece falls. | 02-c |
| 5a | 810-959 | 27-32 s | The shoe comes down. Impact in frame 885. The ground shakes. | none |
| 5b | 960-1079 | 32-36 s | The phone falls (frame 985). The post has the title "life from the eyes of an ant". | none |
| 6a | 1080-1199 | 36-40 s | Dust storm | none |
| 6b | 1200-1379 | 40-46 s | Rain. The colour goes to grey. | none |
| 7a | 1380-1529 | 46-51 s | The viewer carries a glowing piece through the dark nest to the larvae | 02-d |
| 7b | 1530-1649 | 51-55 s | End on the compound eye. No viewer antennae. | none |

The grey-box version (Workbench, 1280x720, each 15th frame) is `final/greybox.jpg`. The four views of each asset are in `final/turntables.jpg`.

## Compare rounds
A round is: render stills, look at them, write the largest differences, correct them. Shots without a reference were compared with the text of the prompt.
The rounds t1 to r6 had separate pictures. From round "time" on, reference and still are together in one picture.

| Shot | Rounds | Number |
|---|---|---|
| 1 | t2 r1 r3 r4 r5 time r7 r8 r10 | 9 |
| 2 | t2 r5 time r8 | 4 |
| 3a | t1 r1 r4 r5 r6 time r7 r8 r9 r10 | 10 |
| 3b | t1 r1 time r8 | 4 |
| 4a | t3 r1 r3 r4 r5 time r7 r8 | 8 |
| 4b | t3 r1 r4 time r8 | 5 |
| 5a | t3 r2 r3 r6 time r8 r9 | 7 |
| 5b | t3 r2 r5 time r8 r9 r11 | 7 |
| 6a | t4 r2 time r8 | 4 |
| 6b | t4 r2 r3 r4 r5 r6 time r8 r9 r10 r12 | 11 |
| 7a | t4 r2 r3 r4 r5 r6 time r7 r8 r11 | 10 |
| 7b | t4 r2 r4 r5 time r8 | 6 |

Three largest differences in each round, and the correction:

- **t1-t4, r1**: (1) hairs grew into the body, because the faces of the meshes were inverted; (2) the haze hid the shoe and the phone; (3) the bear was pale pink. Corrected: face direction, haze value, deep red scattering.
- **r2**: (1) too many ant hairs; (2) viewer antennae white and thick; (3) splash rings with triangular jets, black water drops. Corrected: number of hairs, material, 17 to 23 round jets, water lets light through.
- **r3**: (1) hairs still too many (the edit of r2 was not applied); (2) fibres in front of the face in shot 1; (3) sharp splash edges. Corrected in r4.
- **r4**: (1) glowing piece without detail; (2) crowns not visible, only black lines; (3) grass blades too dark. Corrected: thin-film water material, light through the blades.
- **r5**: (1) crowns look like milk; (2) glowing piece too bright; (3) an ant passes directly in front of the camera in shot 4b (seen in the grey-box version). Corrected.
- **r6**: (1) one moss cushion hides the lead ant; (2) viewer antennae too pale; (3) glowing piece still flat.
- **time** (3 frames of each shot, 100%): (1) viewer antennae stand vertical, the reference antennae lean outward and are sharper; (2) shot 1 is orange, the reference is brown and red; (3) too much haze in the grass, too much violet fibre in the nest. Corrected: new antenna position, lens opening 0.055 mm in place of 0.085 mm, lights, haze 0.0011 in place of 0.0024, half of the root hairs.
- **r7**: (1) shot 1 still too orange; (2) grass canopy too closed; (3) the stones in the grass too brown. Corrected: colour of the straw, 25% fewer blades, grey stones.
- **r8**: (1) trouser leg and shoe flat grey from haze; (2) black edges on the splash crowns; (3) larvae with an open black end (seen in the turntable). Corrected.
- **r9**: (1) crown edges still darker than real water; (2) stones in shot 3a rounder than in the reference; (3) mandible hairs in shot 1 more than in the reference. Corrected in r10: (1) and (2). Not corrected: (3).

## Render time
- Set "time" (48 samples, before the look changes): mean 23.9 s per frame. Another Blender program used the GPU at the same time, thus this value is not a clean measurement.
- A script that compared render settings (deleted) was rejected. It gave about 0.87 s for 1 sample and for 48 samples, which is not possible. I did not find the cause. A second script that wrote the pictures and read the sample counter gave, for shot 4b: 48 samples 10.8 s, 12 samples 3.2 s, 1 sample 0.76 s.
- Set "time24" (24 samples, GPU lock taken, sample counter 24 of 24 in all 36 frames): mean 6.37 s per frame.
- `render.py` now stops when Cycles reports no sample for a frame, thus a failed render cannot become a film frame.
- Draft (480x270, 5 samples, all 1,650 frames): 886 s. The pop test found frame 1145: the pavement was black from this frame to the end of shot 6a. The same frames were correct in a new Blender process, thus the frame data is correct. The cause is not known. `render.py` now compares the black area of each frame with the frame before it, rejects a sudden increase of 1% of the picture or more, and `film.sh` does the frame again in a new process. Test on the stored frames: bad frame rejected, good frame accepted.
- The first limit of 1% missed frames 729 and 730 of the final render. The limit is now 0.3% for the bright shots, and `black.py` checks the full film.
- **r11, r12** (after the draft): (1) splash crowns looked like white paper, corrected with less scattered light; (2) a single straight root hair crosses the picture near frame 1454, not corrected; (3) the photo on the phone was old, replaced.

The logs and the rejected frames are in `logs/`. The test stills were deleted.
