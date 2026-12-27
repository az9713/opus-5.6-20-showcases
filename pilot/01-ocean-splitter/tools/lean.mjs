// walls stay after release, then lean in slowly; whale throw with the mouse only (no state is written)
import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const { chromium } = createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json')('playwright');
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--force_high_performance_gpu'] });
try { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); await p.goto(pathToFileURL('index.html').href); await p.waitForFunction('window.__ready'); const S = () => p.evaluate(() => ({ W: +window.__game.U.uW.value.toFixed(2), lean: +window.__game.U.uLean.value.toFixed(3), mode: window.__game.s.mode })), W = ms => p.waitForTimeout(ms);
  let mx = 640, my = 360; await p.mouse.move(mx, my); await p.mouse.down(); await W(4000); await p.mouse.up(); for (let i = 0; i < 5; i++) { console.log('after release', i * 6, 's', JSON.stringify(await S())); await W(6000); }
  await p.mouse.down(); await W(2500); await p.mouse.up();
  const turn = async f => { for (let k = 0; k < 60; k++) { const q = await p.evaluate(f); if (Math.abs(q[0]) < 25 && Math.abs(q[1]) < 25) return; mx += Math.max(-120, Math.min(120, q[0])); my += Math.max(-120, Math.min(120, q[1])); await p.mouse.move(mx, my); await W(20); } };
  await turn(() => { const g = window.__game.G, e = g.eye(); let b = null; for (const w of g.whales) { const d = w.p.clone().sub(e), l = d.length(); if (!b || l < b.l) b = { l, y: Math.atan2(-d.x, -d.z), p: Math.asin(d.y / l) }; } const a = b.y - g.yaw; return [-Math.atan2(Math.sin(a), Math.cos(a)) / .0021, -(b.p - g.pitch) / .0021]; });
  await p.mouse.down({ button: 'right' }); await W(2500); console.log('held', (await p.evaluate(() => window.__game.s.held)));
  await turn(() => { const g = window.__game.G, d = g.U.uD.value, a = Math.atan2(-d.x, -d.y) - g.yaw; return [-Math.atan2(Math.sin(a), Math.cos(a)) / .0021, -(.15 - g.pitch) / .0021]; }); await W(900); await p.mouse.up({ button: 'right' }); await W(150); console.log('thrown', JSON.stringify(await p.evaluate(() => window.__game.s.whales.map(w => w.st)))); await W(5000); console.log('splash at t =', await p.evaluate(() => window.__game.s.lastSplash));
} finally { await b.close(); }
