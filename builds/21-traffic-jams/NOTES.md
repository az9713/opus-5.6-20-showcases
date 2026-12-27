# Showcase 21 - work notes

## Picture rounds
Eight rounds (the maximum of the prompt). There are no reference frames, so each round compares the pictures with the four descriptions in the prompt. For each round: the three largest differences, then the one that I corrected.

| Round | Three largest differences | Corrected |
|---|---|---|
| 1 | b: too much daylight, cars not visible. a: a seam in the wood. c: the sky is black. | Darker dusk, a backdrop, stronger light under the cars, fewer triangles for far trees |
| 2 | b: cars still too thin. b: water too bright. b: street lamps look like amber cars. | The room gets darker when the camera goes up, far lamps get weaker. Brass scale round the ring, nearer camera for a |
| 3 | c: camera shows few cars. c: lamps not warm. b: roofs too bright. | Camera for c selected from a sheet of positions, warmer lamps, quieter roofs |
| 4 | b: red lines weak. d: the jam is not gone. b: water flat. | Glow of the cars and water. Looking at d showed a fault in the model: jams at junctions did not clear. Corrected in the model |
| 5 | d: cars still stand at the signal. c: the front of the picture is empty, cars small. c: no lamp light on the roofs. | d now shows a moment when the lanes are free. Nearer and higher camera for c |
| 6 | b: red waves thin. b in grey: waves difficult to see. d: small text is weak on a light ground. | Light of standing cars is wider and stronger, text has a shadow. Lamp light on the roofs |
| 7 | b: small blue and violet marks on the water beside jams. b in grey: better, not perfect. c: the nearest cars are out of focus. | The marks: the mirror picture had an alpha above 1, so the water became darker than black. Limited to 1 |
| 8 | No large difference that one more change corrects. | Stop |

## Grey check
"Is the wave visible without colour?" Ring: yes. The standing cars are dark and close together, the free cars have long light cones. City from above: yes, but less clearly. Standing cars join to continuous bright lines, moving cars are separate dots.

## Colour-blind check
Simulated red-weak and green-weak sight (start page, "Colour check"). Standing cars become dark yellow, free cars stay white-blue, and the brightness and the spacing are also different. Nobody with this type of sight has tested it.

## Faults found on the way
- Cars waited for more than 300 s at a green signal. A waiting car at a red signal held a place in the next street. Corrected: only a car with a green signal can hold a place.
- Only one car at a time could enter a street. Corrected: the rule now counts how many cars fit when all of them stop.
- Cars that turned off could clip the car behind them with the tail (65 to 123 pairs in 30 minutes). Corrected: the car behind now also sees a tail that is still in the junction, and a waiting car becomes straight along its own path. 16 to 21 pairs stayed, at two tight U-turns. Corrected: only one car at a time in a tight turn (`folds` and `gate` in `src/city.js`), and a stop line moves back where a turning car needs the room. Now 0 pairs in five runs.
- Removing cars does not free the city at once. After a change from 3,000 to 1,000 cars the mean speed stays low for about 10 minutes and needs 15 to 20 minutes to come near its new value. The sentence of switch 4 says this.
- The model stopped for ever at Start on a fast computer. The review found it. The page asked for new steps only after it had used one, and Start emptied the queue. Corrected: each picture fills the queue again.
