# Six million years of walking: report

Film: `evolution-walk.mp4` (1920x1080, 30 frames per second, 1,740 frames, 58.0 s, H.264 CRF 16, AAC sound, 251 MB).
Sound: `soundtrack.wav` (made by `tools/sound.mjs`). Scene: `index.html?play` plays it live in Chrome (needs a GPU; first picture after about 17 s).
Final pictures: `final/a.png` to `final/d.png`, and `final/*_compare.jpg` (reference above, film below). Shot list and compare log: `NOTES.md`.
Compare rounds: 6. No frame is equal to the reference.

## Render
- GPU string: `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU (0x000025A2) Direct3D11 vs_5_0 ps_5_0, D3D11)`
- Time test: 10 frames at 1920x1080 with 32 samples each took 0.63 s each. Calculated: 1,740 x 0.63 s = about 18 minutes. Measured: 1,024 s = 17 minutes (0.58 s each).
- 32 jittered samples for each frame (the prompt asks for 16). The same samples give edge smoothing, motion blur, depth of field and soft shadows.

## Tests
| Test | Result |
|---|---|
| `node tools/walkcheck.mjs`: foot slide on the ground | PASS, 0.000 mm |
| `node tools/same.mjs`: the same second gives the same picture after a jump | PASS with a limit. At 640x360, at most 336 of 921,600 values differ (0.04%), by at most 12 of 255. Repeated on the final build. The cause is not known. An earlier run in the work log had 547 different values. |
| `tools/pops.py` on the final frames | largest value 65.9 of 255 at 18.70 s. The frames at 17.9, 18.7, 45.1 and 52.1 s were examined one by one: the jumps are the edges of passing columns, and there is no pop |
| ffprobe | 1,740 frames, 58.0 s picture and sound |
| Sound level | -13.6 LUFS, peak -1.3 dBFS, no bad sample |
| Contact sheet of the final film, one frame each second | examined, no cut and no missing part |

No person has listened to the sound.

## What is still worse than the reference
- **a (forest, 2.3 s):** The reference has one bright sun spot between dark trees; my light is more even, and the trees are paler. The ape stands higher and its arm does not reach forward so far. The ferns near the camera are soft green spots; the reference shows clear fern leaves. The fallen trunk is almost out of the picture.
- **b (cave, 21.4 s):** The wall has a round top; the reference has sharp points. The person is lighter than the reference silhouette, and the torch light is smaller. The snow is thicker and hides the calm background. The small red paintings are fewer and less clear. The mammoth and the fir trees of the next period are already in the picture. A dark column starts to come in at the right edge.
- **c (ice, 25.0 s):** The mammoth is so near that its legs and tusks are partly out of the picture or hidden; the reference shows two complete animals. The fur coat is brown and lighter; the reference is almost black. More rocks fill the ground, so the snow surface is less calm. There are more snow streaks in the air.
- **d (city, 43.9 s):** The windows are larger and more regular. The cars are large, round and grey; the reference has flat, dark cars with a clear light edge. The red mist at the left is weaker. There are more lamps and a large traffic light, so the picture is less calm. The person has less light at the edge.
- **All frames:** The columns that hide the change of clothes are plain dark areas, 8 times in the film (corrected on 26 December; the first report said 7). In the ice frame the figure looks more like an ape than a person in fur. At about 47 s a car stands on the launch site.

## Choices
- The body is not a skinned mesh. It is one smooth surface calculated from the bones in the shader, with 3D fur strands, hair and cloth. The edge has no seams at the joints.
- The changes: the first three periods and the last two change without a foreground object. The other changes also use an object that passes near the camera.
- The film goes to black in the last 1.5 s. This is the only fade.

## Sources for the date texts
| Text in the film | Source |
|---|---|
| Forest, 8 to 6 million years ago | https://humanorigins.si.edu/evidence/human-fossils/species/orrorin-tugenensis |
| First steps on two legs, about 4.4 million years ago (Ardipithecus) | https://humanorigins.si.edu/evidence/human-fossils/species/ardipithecus-ramidus |
| Savanna, 3.85 to 2.95 million years ago (Australopithecus afarensis) | https://humanorigins.si.edu/evidence/human-fossils/species/australopithecus-afarensis |
| Making fire, about 400,000 years ago (Barnham) | https://www.nhm.ac.uk/discover/news/2025/december/earliest-fire-making-dating-back-400-000-years-unearthed-in-suffolk-england.html |
| Cave paintings, 37,000 to 28,000 years ago (Chauvet) | https://pmc.ncbi.nlm.nih.gov/articles/PMC4855545 |
| Ice age, 26,500 to 19,000 years ago (last glacial maximum) | https://www.usgs.gov/publications/last-glacial-maximum |
| First fields, 11,000 to 10,000 years ago | https://www.journals.uchicago.edu/doi/10.1086/658367 |
| First cities, 3200 to 2500 BCE (Uruk, Great Pyramid) | https://www.metmuseum.org/essays/uruk-the-first-city , https://www.worldhistory.org/image/15685/the-great-pyramid-of-giza-c-2560-bce/ |
| Iron and gas light, 1779 to 1812 (Iron Bridge, first gas company) | https://english-heritage.org.uk/visit/places/iron-bridge/history , https://en.wikipedia.org/wiki/Street_light |
| City, today | no source necessary |
| Launch site, 1961 to today | https://science.nasa.gov/resource/yuri-gagarin-first-human-in-space/ |
| Space, 1965 to today (first spacewalk) | https://www.nasa.gov/history/space-station-20th-spacewalking-history/ |

Limits of the science: it is not certain that the common ancestor walked on its knuckles. The oldest sailing boats are later than the first fields. Uruk and the pyramids are in different countries. The final credits say: "This is an artistic simplification. Human evolution is a branching tree, not one line."

## Cost
About $22.65 API value, with 3 advisor-type calls for $4.04. The value was read at the end of the build. It can include the first minutes of the agents for showcases 09 and 16. No paid service was used.
