// Esc and focus-loss test in a hidden Chrome. Usage: node tools/esc.mjs [index.html] [picture.jpg]
import { createRequire } from 'module'; import path from 'path'; import { pathToFileURL } from 'url';
const { chromium } = createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json')('playwright');
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=d3d11', '--force_high_performance_gpu'] }); let bad = 0; const errs = [];
try { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
  await p.goto(pathToFileURL(path.resolve(process.argv[2] || 'index.html')).href); await p.waitForFunction('window.__ready');
  const S = () => p.evaluate(() => ({ ...__game.s, pose: 0, msg: getComputedStyle(document.getElementById('load')).display !== 'none', lmb: G_().lmb, held: !!G_().held })), W = ms => p.waitForTimeout(ms), ok = (n, c, x) => { if (!c) bad++; console.log(c ? 'PASS' : 'FAIL', n, x === undefined ? '' : JSON.stringify(x)); };
  await p.evaluate(() => { window.G_ = () => __game.G; }); let x = 300; const turn = async () => { const a = (await S()).yaw; for (let i = 0; i < 8; i++) await p.mouse.move(x += 10, 360); await W(80); return Math.abs((await S()).yaw - a); };
  await W(300); await p.mouse.move(x, 360); ok('before the first click, the mouse does not turn the view', await turn() === 0);
  await p.mouse.down(); await W(1500); await p.mouse.up(); let s = await S(); ok('click locks the mouse and opens the sea', s.lock && s.W > 3, s.W); ok('locked: the mouse turns the view', await turn() > .1);
  // path 1: the page gets the Esc key. path 2: Chrome removes the lock itself (exitPointerLock gives the page the same event). path 3: the same, while W and the left button are down.
  for (const [n, free] of [['Esc key', () => p.keyboard.press('Escape')], ['Chrome removes the lock', () => p.evaluate(() => document.exitPointerLock())], ['Esc while W and left button are down', async () => { await p.keyboard.down('w'); await p.mouse.down(); await W(200); await p.keyboard.press('Escape'); }]]) {
    await free(); await W(300); s = await S(); ok(n + ': mouse is free, message and key list show', !s.lock && s.msg && s.keys, { lock: s.lock, msg: s.msg, keys: s.keys }); const t = await turn(); ok(n + ': the mouse does not turn the view', t === 0, t);
    const a = (await S()).pos; await W(400); const c = (await S()).pos; ok(n + ': the player stands still', Math.hypot(a[0] - c[0], a[2] - c[2]) < .3 && !(await S()).lmb, Math.hypot(a[0] - c[0], a[2] - c[2])); if (n[0] === 'E' && process.argv[3]) await p.screenshot({ path: process.argv[3], type: 'jpeg', quality: 85 });
    await p.mouse.up(); await p.keyboard.up('w'); await W(1500); const w0 = (await S()).W; await p.mouse.down(); await W(400); await p.mouse.up(); s = await S(); ok(n + ': one click continues', s.lock && !s.msg && !s.keys, { lock: s.lock, msg: s.msg }); ok(n + ': that click does not split the sea', s.W <= w0 + .05, [w0, s.W]); ok(n + ': the mouse turns the view again', await turn() > .1);
  }
  ok('no console errors', !errs.length, errs);
} catch (e) { bad++; console.log('SCRIPT', e.message); } finally { await b.close(); } console.log(bad ? bad + ' FAILED' : 'ALL PASSED'); process.exitCode = bad ? 1 : 0;
