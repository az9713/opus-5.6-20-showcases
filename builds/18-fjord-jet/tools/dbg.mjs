// node tools/dbg.mjs shot out.png "js to run before the picture"
import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const { chromium } = createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json')('playwright');
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--force_high_performance_gpu'] });
try { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', e => console.log(e.message)); await p.goto(pathToFileURL('index.html').href + '?shot=' + process.argv[2]); await p.waitForFunction('window.__ready'); console.log(await p.evaluate('__lap.join(", ")')); console.log(JSON.stringify(await p.evaluate(process.argv[4] || '0'))); await p.waitForTimeout(300); await p.screenshot({ path: process.argv[3] }); } finally { await b.close(); }
