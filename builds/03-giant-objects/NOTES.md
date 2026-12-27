# Giant objects - notes

## Shot list (30 frames per second, 900 frames)
| Shot | Frames | Place (elevation data) | Object | Camera |
|---|---|---|---|---|
| 1 | 0-149 | open sea (calculated waves) | steam iron, 152 m | goes slowly past, 92 m high |
| 2 | 150-299 | Elk Mountains, Colorado | wooden clothes peg, 440 m, pulls a snow sheet of 1.5 x 1.35 km | goes forward |
| 3 | 300-449 | Marble Canyon, Arizona | presser foot and needle, sole 510 m long | goes forward |
| 4 | 450-599 | White River valley, Vermont | vacuum cleaner head, 600 m wide | goes down slowly |
| 5 | 600-749 | Great Aletsch glacier, Switzerland | brass zipper, slider 90 m | goes back before the slider |
| 6 | 750-899 | Lake Garda, Italy | match, burner ring on the horizon (radius 5 km) | goes down slowly |

## Compare rounds (three largest differences, then the correction)
### Round 1 (first colour stills)
- Shot 1 (03-a): sea has no relief; foam looks like ice floes; no sky in the frame. -> wave height fixed to 7.4 m, foam only on crests, camera lower.
- Shot 2 (no reference; target = aerial photo): sheet lies on the steep west wall; cabin cannot be seen; rock too brown. -> sheet moved 420 m to the east, cabin nearer and larger, grey rock.
- Shot 3 (03-b): foot outside the frame; all ground is orange; no horizon. -> foot 850 m farther along the canyon, pale and red ground zones, camera lower and flatter.
- Shot 4 (03-c): fog in front of the nozzle; village too small; picture too dark. -> fog front 230 m behind the mouth, camera 800 m nearer, more sun.
- Shot 5 (03-d): no sky; opening too wide at the slider; ice slabs look like tiles. -> camera farther and flatter, softer opening curve, irregular cracks.
- Shot 6 (no reference): match flame missing; gas flames white; morning brown. -> flame colour uses its own height value, darker blue flames, new dawn colours.

### Round 2
- Shot 1: foam patches are too large with hard edges; tan speckles from the mirror picture of the sun lamp; iron at the left edge, the wake cannot be seen. -> waves shorter (60 m) and lower (5.8 m) for a larger scale, lamp not visible in reflections, camera goes with the iron.
- Shot 2: trees and grass too dark; cabin small and dark; stream has cartoon colours. -> more sun, lighter grass, darker water, more powder at the hem.
- Shot 3: foot cut at the lower edge; dust is one smooth brown roll near the camera; river cannot be seen. -> camera higher and farther, dust only near the needle with half the puff size.
- Shot 4: the head hides the village; church cannot be seen; light too weak. -> path of the head moved about 100 m to the right, camera 150 m nearer, sun 28 % stronger.
- Shot 5: slider covers 45 % of the lower frame; teeth too thin; meadow in shade. -> camera 110 m farther back and 34 m higher, teeth 1.32 times larger with 17 m pitch, meadow 8 m higher and lighter.
- Shot 6: dark rim too wide; match flame small and pink; morning land brown. -> thinner rim, larger flame with less power, sky fill light at dawn.

### Round 3
- Shot 1: no cloud structure in the sky; distant foam is a pattern of equal dots; horizon too bright. -> calculated storm clouds, foam fades with distance, less haze.
- Shot 2: no large fault against the target; the sheet looks like felt. -> kept.
- Shot 3: ground too pale; dust only at one side; dust too dark. -> warmer ground, more puffs at the sole, lighter dust.
- Shot 4: fog lay in front of the head. Cause: Blender kept an old volume in memory, because two frames used the same file name. -> each frame has its own file name.
- Shot 5: opening too short; far end has a sharp point; rock too brown. -> opening 1,250 m long with a rounder end, grey rock.
- Shot 6: flames too long and white. -> 84 flames, 38 % shorter, darker blue.

### Round 4 (after the grade, next to the references)
- Shot 1: sea too green; foam has no long white threads; grade gave a green tint. -> bluer water, thread foam along the wind, grade only in RGB.
- Shot 2: compared with frame 225 of round 3: grass, light and powder are better. No new change.
- Shot 3: ground paler and less red than 03-b; dust still a streak; rope has simple stitches, the reference has loops. -> ground colour multiplied by (0.88, 0.72, 0.66).
- Shot 4: forest has one orange tone, the reference has dark green zones; less haze. -> green zones in the forest, 29 % more haze.
- Shot 5: brass too yellow; meadow too regular; ice more blue than in 03-d. -> paler brass, darker plant patches.
- Shot 6: match flame has a pink tone in AgX. -> more yellow in the flame, flame 36 % taller.

### Round 5 (after the draft of the full film)
- Draft: 480 x 270, 12 samples, every third frame (300 frames, 824 s of GPU time). I looked at one frame for each second. The pop test found 0 pops.
- Shot 1: steam has no structure. -> more noise at the edge of each puff, 23 % less density.
- Shot 3: rocks had the colour of the river (missing material values); dust was a smooth roll. -> material values added; dust comes from groups of points at both sides of the sole.
- Shot 4: birds could not be seen (dark, 11 m wings). -> white birds, wings 19 m. This is larger than a real bird.
- Shot 5: the opening moved only 14 m in each second; the change was hard to see. -> slider 31 m in each second, opening becomes 55 m wider at each side during the shot.
- Shots 2 and 6: no change.

### Last comparison (final film, no more changes)
- Shot 1: sky has less contrast than 03-a; the smooth wake shows as horizontal lines; the side of the iron is almost straight.
- Shot 2 (no reference): sheet is already lifted at the first frame; surface looks like felt; powder is mostly at the left edge.
- Shot 3: ground is more red than 03-b and has fewer colour zones; a gap stays open below the rope; dust is mostly at the right side; the plateau has a repeated pattern of feather-shaped erosion marks.
- Shot 4: trees look like groups of balls; houses stand in rows; less haze than 03-c.
- Shot 5: opening is symmetrical and its far end is angular; ice towers are regular; teeth are simple bars.
- Shot 6 (no reference): gas flames are smooth cones; match flame is pale; sun disc has almost no texture at the end.
