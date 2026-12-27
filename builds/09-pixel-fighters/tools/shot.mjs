// node tools/shot.mjs a,b,c round1 [w h]  -> shots/<round>/a.png and a side-by-side a_cmp.jpg
import { createRequire } from 'module'; import fs from 'fs'; import { execFileSync } from 'child_process'; import path from 'path'; import { pathToFileURL, fileURLToPath } from 'url';
const { chromium } = createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json')('playwright');
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), [, , list = 'a,b,c,d', out = 'work', w = 1280, h = 720, extra = ''] = process.argv;
const dir = path.join(root, 'shots', out); fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--force_high_performance_gpu','--disable-gpu-watchdog','--mute-audio'] }); let bad = 0;
try {
  const ctx = await b.newContext({ viewport: { width: +w, height: +h }, offline: true });
  for (const s of list.split(',')) {
    const p = await ctx.newPage(); const seen = {}; p.on('console', m => { const t = m.text(); if (!seen[t]) { seen[t] = 1; console.log(s, m.type(), t.slice(0, 1800)); } if (m.type() === 'error') bad = 1; }); p.on('pageerror', e => { bad = 1; console.log(s, 'PAGEERROR', e.stack.slice(0, 600)); });
    const t0 = Date.now(); await p.goto(pathToFileURL(path.join(root, 'index.html')).href + `?shot=${s}${extra}`);
    try { await p.waitForFunction('window.__ready===true', null, { timeout: 40000 }); } catch { console.log(s, 'NOT READY'); bad = 1; }
    const g = await p.evaluate('window.__gpu'); if (!/NVIDIA/.test(g || '')) { bad = 1; console.log('WRONG GPU', g); }
    const f = path.join(dir, s + '.png'); await p.screenshot({ path: f }); console.log(s, ((Date.now() - t0) / 1000).toFixed(1) + 's');
    const ref = path.join(root, '../../shots', `09-${s}.jpg`);
    if (fs.existsSync(ref)) execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', ref, '-i', f, '-filter_complex', '[0]scale=1280:720[a];[1]scale=1280:720[b];[a][b]vstack', '-q:v', '3', path.join(dir, s + '_cmp.jpg')]);
    await p.close();
  }
} finally { await Promise.race([b.close(), new Promise(r => setTimeout(r, 4000))]); }
process.exit(bad);
