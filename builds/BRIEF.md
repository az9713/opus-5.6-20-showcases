# Brief for one showcase builder (the project owner sleeps; nobody can answer questions)
Root: C:\Users\YOU\Downloads\opus_5.6_20_use_cases_sahand . Your prompt file is prompts/NN-*.md. Do all of it. Write files ONLY in builds/NN-name/ (your own folder; same name as the prompt file).
The user approved autonomous work. Decide open points yourself, and list them in REPORT.md.

## Hard rules
- No paid service of any type (Runpod, fal, ElevenLabs, Higgsfield, paid Colab). No cloud GPU, no connector, no MCP server. No git, no push, no publish, no upload.
- Never put the project owner's name, email or project name in an outside request. You need no outside request, except a search for a source if the prompt asks for facts.
- Do not take over the laptop: headless Chrome only (Playwright, see below), Blender only with -b. No visible window, no mouse, no sound playback, no desktop notification.
- Never kill a process by name. Kill only a PID that you started and captured. Do not touch other builds, `pilot/`, `prompts/`, `shots/` (root), `index.html` (root), HANDOFF.md.
- Everything is made in code: no downloaded models, images, fonts, samples. No real brands, logos or real people. No sexual content.
- Copy node_modules + package.json + build.mjs from builds/18-fjord-jet if you need three.js + esbuild (that is a copy on disk, no install). You may read builds/18-fjord-jet and builds/19-evolution-walk (src/, tools/, NOTES.md, REPORT.md) as working examples: engine, sampling, post chain, render script, pop test, sound script. Reuse code.
- Smallest set of files that does the job.

## Machine
Windows 11, RTX 3050 Laptop 4 GB, i.e. one GPU for all agents. Git Bash. Chrome: C:/Program Files/Google/Chrome/Application/chrome.exe, headless, args ['--use-angle=d3d11','--force_high_performance_gpu','--disable-gpu-watchdog']; Playwright: createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json')('playwright'). ffmpeg and python (numpy, Pillow) are present. Blender: C:/Program Files/Blender Foundation/Blender 5.3/blender.exe.
The renderer string must name NVIDIA; check it.
**Up to two other agents use the same GPU and 32 GB RAM. Run at most two of your own Chrome processes at the same time.** Short stills are free. For a frame-rate measurement or a render longer than 2 minutes, take the lock first: `mkdir ../.gpu-lock` (in builds/) succeeds = you have it; write your NN and the epoch time into ../.gpu-lock/owner; `rm -r ../.gpu-lock` when you finish or fail. If it is taken, do other work, then try again with a background until-loop. A lock older than 100 minutes is dead: remove it.
Keep a full film render below about 60 minutes: choose samples and resolution from the 10-frame time. "Tell me the number before the render": write the number in REPORT.md and start; the project owner has approved it.

## Way of working
1. Save the start time (`date +%s > .start`). Look at every reference frame (shots/NN-*.jpg) before code.
2. Big idea first, then grey-box, then look. Put most effort in the picture. Compare your stills with the reference in one montage (reference above, yours below) and write the three largest differences each round in NOTES.md. At least the number of rounds that the prompt asks for.
3. Commands: split slow work into independent parts in parallel; a check script takes about one minute. Use run_in_background for long renders; do not poll with sleep loops.
4. Look at pictures as contact sheets, to save context. Do not print big files. Target: 60 to 100 minutes of work in total. Do not stop at a first version that has clear faults; do not polish forever.
5. Interactive work: test with simulated input in headless Chrome: start, each key or button, pause/Esc, no console error, no NaN; measure the frame rate at 1920x1080 with the lock. Every game shows its keys on the start screen and in a pause menu (Esc/M).
6. Films: a pure function of time, resumable PNG render (write .tmp, then rename), ffmpeg H.264 CRF 16 yuv420p + AAC, check with ffprobe (frames, seconds, size), check pops on the final frames, look at one frame per second of the final film. Delete your own frame folder after the film is verified.
7. Finish: final/ with comparison pictures, REPORT.md: render time or frame rate, GPU string, number of rounds, tests with result, open choices, what was not done, and for each reference frame an honest list of what is still worse. Never claim a match that the pictures do not show. Cost: `python ../../tools/usage.py $(cat .start) <text>` where the text is `agent-ashowNN` with your number, for example `agent-ashow06`; write the value.
Write documents in short plain sentences (ASD-STE100): no idiom, exact numbers.

## Final answer to the main session (max 150 words)
Path of the result, tests passed/failed, frame rate or film data, rounds, the 3 worst remaining faults, what was not done, time and cost.

## Additions (2026-12-26)
- If the prompt orders a tool or engine that you cannot test under these rules, do not replace it. Stop and report.
- Use the reference frames for look and composition. Do not copy their texts, names or characters word for word; write your own.
- Do not start sub-agents. Do the work yourself. The PC has one GPU, and sub-agents break the limit of three agents.
- A message to the main session gets no answer while you work. If you need a decision, stop and give your question as the final answer.
