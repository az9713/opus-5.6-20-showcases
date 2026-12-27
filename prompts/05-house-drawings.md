Design a two-story American house and deliver a complete set of architectural drawings as one editable DXF file, plus a 30-second film that shows how the drawings become a 3D house.

REFERENCE FRAMES (look at each one before you start)
- shots/05-a.jpg: first floor plan with dimensions, furniture and door tags
- shots/05-b.jpg: all six sheets next to each other
- shots/05-c.jpg: walls rise out of the plan in 3D
- shots/05-d.jpg: the finished house with siding, stone base and lit windows

THE HOUSE
- 4 bedrooms, 3-car garage, about 4,600 square feet, two floors. Modern farmhouse style: white board-and-batten siding, stone base, dark shingle roof, wood garage doors, covered porch, chimney.
- First floor: foyer, study, great room with fireplace, kitchen with island and pantry, breakfast area, dining room, primary bedroom with bath and closet, laundry, mudroom, powder room. Second floor: three bedrooms, two baths, loft.

THE DRAWINGS (Python with ezdxf, units in inches, real layers, blocks, dimensions and text styles)
A-101 first floor plan, A-102 second floor plan, A-103 roof plan, A-201 front and rear elevations, A-202 side elevations with door and window schedules, A-301 two building sections and a wall section. Each sheet has a title block, scale 1/4" = 1'-0", north arrow, room names with sizes, and door and window tags that agree with the schedules.
Keep ONE Python model of the house (walls, openings, levels, roof planes). Generate each sheet, the schedules and the 3D model from it. So the sheets cannot disagree.

CHECKS (write them as a script that prints pass or fail for each check)
- Doors do not hit each other, fixtures or stairs. Bath clearances, hall widths, stair rise and run, egress window size, room sizes, closed wall loops, each opening is in a wall, the plan and the elevation agree for each window, the roof drains.
- Use the 2021 IRC as the source of the limits. State each limit and its section number. If you are not sure of a number, mark it "verify". Do not invent a section number.

THE FILM
- three.js, dark CAD style. The lines draw themselves with a cursor and a command line. Then the sheets lie in space, the walls rise, the elevations fold up, the roof closes, and the materials appear.
- Render it offline: `window.seek(t)` draws the exact picture for second t. Save PNG frames with real Chrome and join them with ffmpeg.

RULES
- Open the DXF again with ezdxf, run its audit, and render each sheet to PNG. Look at each sheet at full size. Correct overlapping text and dimensions.
- Write on each sheet: "Concept design. Not for construction. A licensed architect must review it."
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Make a program with room sizes and a bubble plan. Check the areas. Then draw the walls.
2. Run the checks after each change. All checks must pass before you start the film.
3. Compare the plan, the sheet set and the finished house with the reference frames. Do at least 4 rounds.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
