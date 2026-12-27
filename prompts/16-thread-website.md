Design and build a one-page website for a fictional AI reasoning model with the name "Skein". The idea of the design: thinking is thread. Make visuals look better than a normal landing page.

REFERENCE FRAMES (look at each one before you start)
- shots/16-a.jpg: hero: woven coloured threads fill the screen behind a large white headline
- shots/16-b.jpg: 96 coloured lines open like a fan, with a large counter
- shots/16-c.jpg: woven basket pattern section with an effort slider
- shots/16-d.jpg: thread lines connect claims in an answer to clauses in a source document

ART DIRECTION
- Pale mint page, deep forest green text, and thread colours: coral, amber, leaf green, blue, pink. Very large, tight grotesque headlines (use a free font such as Bricolage Grotesque or Schibsted Grotesk, embedded in the file). Thin dark green outlines and round corners. A floating navigation bar with a thread that shows the scroll progress.
- All images are thread patterns that you draw live with WebGL or canvas: flowing strands with highlight and shadow, basket weave, knit, string-art curves. No stock pictures, no gradient blobs, no icon grid.

SECTIONS (the thread continues from one section into the next)
1. Hero "Skein thinks it through." The threads weave when the pointer moves. A panel shows a puzzle, and the reasoning steps appear one by one.
2. "It opens every way in." While I scroll, 96 lines open like a fan. Labels show different first ideas. The counter shows 96.
3. "It lets go of what breaks." Lines fall away with a crossed-out reason. The counter goes to 60, 2 and then 1.
4. "Give it a moment, or ten minutes." A woven field and a slider: more time gives a tighter weave.
5. "Pull any thread." An answer with underlined claims. Point at a claim, and a thread goes to the clause in the source document.
6. "One thread is a guess. Together they hold." Cards for contracts, maths, code and plans, with string-art drawings.
7. Price and facts in very large type, each on a coloured thread. Mark them as fictional.
8. Footer: the name "Skein" is made from thread and dissolves when the pointer moves.

COPY: short, concrete sentences. No exaggeration, no words such as "revolutionary" or "seamless". Each sentence must be about this product only.

TECHNICAL RULES
- One `index.html` with no network requests. Scroll effects use position: sticky and one requestAnimationFrame loop. 60 frames per second on integrated graphics.
- Keyboard use, visible focus, contrast 4.5:1, prefers-reduced-motion, and a good layout at 390, 768, 1440 and 2560 pixels width.
- Do not use a paid service (Runpod, fal, ElevenLabs, Higgsfield, paid Colab units). If you think that one is necessary, stop and ask me first, with the price.

WORK LOOP
1. Take screenshots at 8 scroll positions and 3 widths with real Chrome. Compare them with the reference frames for boldness, spacing and thread quality.
2. Correct the three weakest screens in each round. Do at least 3 rounds.
3. Test the slider, the claims and the navigation with simulated input.

FINISH
Save the final comparison screenshots in `final/`. Write `REPORT.md`: what you measured (frame rate or render time, GPU string), the number of compare rounds, and for each reference frame an honest list of what is still worse than the reference. Do not claim a match that the pictures do not show.
