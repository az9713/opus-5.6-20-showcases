import hero from './hero.js'; import fan, { fanY, geo, left, BRK, BAND, WIN, SECOND } from './fan.js'; import { weave, knit, TILT } from './weave.js'; import word from './word.js';
import { rope, curve, fit, ART, css } from './ropes.js'; import { clamp, mix, ss } from './gl.js';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], Q = new URLSearchParams(location.search);
const rm = matchMedia('(prefers-reduced-motion: reduce)'); let still = rm.matches; rm.addEventListener('change', e => { still = e.matches; dirty = true; });
let q = 1, dirty = true, frame = 0; const lockQ = Q.has('q'); if (lockQ) q = +Q.get('q');
const ptr = { x: -9999, y: -9999, on: false, at: -1e4 }; addEventListener('pointermove', e => { ptr.at = performance.now(); ptr.x = e.clientX; ptr.y = e.clientY; ptr.on = true; }, { passive: true }); document.documentElement.addEventListener('pointerleave', () => ptr.on = false); addEventListener('pointerup', e => { if (e.pointerType !== 'mouse') ptr.on = false; });
const dpr = (w, h) => Math.min(devicePixelRatio || 1, 2, Math.sqrt(3.4e6 / (w * h))) * q;

// ---------- scenes: drawn only when in view ----------
const scenes = [];
function scene(id, make, args, always) {
  const cv = $(id), s = { cv, id, on: false, last: '' }; try { s.r = make(cv); } catch (e) { console.error(e); } if (!s.r) return s;
  new IntersectionObserver(e => { s.on = e[0].isIntersecting; s.last = ''; }, { rootMargin: '15%' }).observe(cv);
  s.step = (t, dt) => { if (!s.on) return; const b = cv.getBoundingClientRect(), w = b.width, h = b.height, d = dpr(w, h), W = Math.round(w * d), H = Math.round(h * d); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; s.last = ''; }
    const p = { x: ptr.x - b.left, y: ptr.y - b.top, on: ptr.on && ptr.y > b.top - 60 && ptr.y < b.bottom + 60 && (always || performance.now() - ptr.at < 1500) }, a = args(w, h, b), k = JSON.stringify([a, still || !p.on ? 0 : [p.x | 0, p.y | 0]]); if (k !== s.last) s.live = 50; s.last = k; if ((!always || still) && s.live-- <= 0) return; s.r.draw({ w, h, t, dt, ptr: p, still, ...a }); };
  cv.width = cv.height = 32; s.r.draw({ w: 32, h: 32, t: 0, dt: 0, ptr: { x: -99, y: -99, on: false }, still, ...args(32, 32) }); // first draw now: the driver makes its programs before the scroll
  scenes.push(s); return s;
}

// ---------- hero puzzle ----------
const PZ = [
  { q: 'A 5-litre jug, a 3-litre jug and a tap. Measure 4 litres.', a: 'Fill the 5, pour into the 3, empty the 3. Move the last 2 litres across. Fill the 5 again and top up the 3. The 5 holds 4.', s: [['now', 'The jugs have no marks, only full and empty'], ['x', 'Tip the 5 to halfway', 'that gives 2.5'], ['x', 'Start with the 3', 'works, but takes 8 steps'], ['now', 'Start with the 5: 2 litres move to the 3'], ['ok', 'Fill the 5 again, top up the 3 with 1: 4 stay']] },
  { q: 'Nine coins, one of them light. Find it in two weighings.', a: 'Weigh three against three. The light group has the coin. Then weigh one against one from that group.', s: [['now', 'Each weighing has three results: left, right, level'], ['x', 'One against one', 'can take four weighings'], ['x', 'Four against four', 'four coins stay, one weighing is left'], ['now', 'Three against three: it names one group of three'], ['ok', 'One against one from that group: it names the coin']] },
  { q: 'The heat pump failed and we missed a service. Who pays?', a: 'The maker pays for the pump. You pay the first €90 of the visit. Cover ends on 2 May 2029.', s: [['now', 'Read all 9 pages of the warranty'], ['x', 'A missed service ends all cover', 'clause 4.2 names the casing only'], ['now', 'Clause 2.3: the pump is covered for five years'], ['now', '3 May 2024 plus five years ends on 2 May 2029'], ['ok', 'Clause 5.1: the owner pays €90 for each visit']] }];
let pz = 0, pt = 0; const tabs = $$('.panel [role=tab]');
function puzzle(i) {
  pz = i; pt = 0; tabs.forEach((b, k) => { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; }); $('#pp').setAttribute('aria-labelledby', 't' + i); $('#ques').textContent = PZ[i].q; $('#ans').textContent = ''; $('#ans').className = 'ans'; $('#stat').textContent = 'Thinking';
  $('#steps').innerHTML = PZ[i].s.map(([c, a, b]) => `<li class="${c === 'now' ? '' : c}">${c === 'x' ? `<span><s>${a}</s> ${b}</span>` : `<span>${a}</span>`}</li>`).join('');
}
tabs.forEach((b, i) => { b.onclick = () => puzzle(i); b.onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const n = (i + d + 3) % 3; puzzle(n); tabs[n].focus(); } }; });
function stepPuzzle(dt) {
  const L = $('#steps').children, n = L.length; if (pt > n + 2) return; pt = still ? n + 3 : pt + dt * .95; [...L].forEach((l, i) => { l.classList.toggle('on', pt > i + .3); if (PZ[pz].s[i][0] === 'now') l.classList.toggle('now', pt > i + .3 && pt < i + 1.3); });
  $('#bar').style.transform = `scaleX(${clamp(pt / n)})`; if (pt > n + .2 && !$('#ans').textContent) { $('#ans').textContent = PZ[pz].a; $('#ans').classList.add('on'); $('#stat').textContent = 'One line holds'; }
}

// ---------- fan: labels sit on their own thread ----------
const TAGS = [[WIN, 'Fill the 5 first', '6 steps', .70, .74], [SECOND, 'Fill the 3 first', 'Works, takes 8 steps', .50, .30], [48, 'Tip the 5 to halfway', 'That gives 2.5, not 4', .60, .70], [66, 'Mark the side of a jug', 'Nothing here to measure with', .44, .16], [57, 'Fill both, pour one out', 'Ends where it began', .79, .02], [88, 'Weigh the water', 'There is no scale', .66, .55]];
$('#tags').innerHTML = TAGS.map(([i, a, b]) => `<li class="${i === WIN ? 'win' : ''}" style="--c:${css(BAND[Math.floor(i / 19.2)])}"><s>${a}</s><em>${b}</em></li>`).join(''); const tagEl = $$('#tags li'); let tagW = [];
const wrap = $('#think-wrap'); let F = { open: 0, q: 0, fin: 0 };
function stage() {
  const r = wrap.getBoundingClientRect(), H = innerHeight; if (r.top > H || r.bottom < 0) return; let P = clamp(-r.top / (r.height - H)); const pre = clamp(1 - r.top / H);
  if (still) P = P < .38 ? .34 : P < .56 ? .62 : P < .80 ? .74 : 1; // four fixed pictures
  F.open = still ? 1 : clamp(pre * .16 + P / .30 * .84); F.q = clamp((P - .42) / .46); F.fin = ss(.86, .99, P);
  const a = ss(.40, .43, P), b = ss(.42, .46, P), w = innerWidth, h = $('.stage').clientHeight, g = geo(w, h), n = left(F.q);
  $('#h-open').style.cssText = `opacity:${1 - a};visibility:${a >= 1 ? 'hidden' : 'visible'}`; $('#h-cut').style.cssText = `opacity:${b};visibility:${b <= 0 ? 'hidden' : 'visible'}`;
  const shown = Math.round(mix(1, 96, ss(.04, .92, F.open))); $('#num').textContent = P > .4 ? n : shown; $('#cap').textContent = P < .42 ? (shown < 2 ? 'line open' : 'lines open') : n === 1 ? 'line holds' : 'lines left';
  const m = w < 700; TAGS.forEach(([i, , , fx, mx], k) => {
    const el = tagEl[k], x = (m ? clamp(mx, 0, 1) * (w - (tagW[k] ||= el.offsetWidth) - 24) + 12 : Math.min(fx * w, w - (tagW[k] ||= el.offsetWidth) - 14)), dead = i === WIN ? F.q > .84 ? clamp((F.q - .84) / .06) : 0 : clamp((F.q - BRK[i]) / .045), fall = i === WIN ? 0 : clamp((F.q - BRK[i] - .10) / .11);
    let y = fanY(i, m ? w * .7 : x, ss(0, .95, F.open), g); if (i === WIN) y = mix(y, g.yc, ss(0, .45, F.fin)) - 46 * F.fin; const o = ss(.62 + k * .05, .70 + k * .05, F.open) * (1 - (m ? ss(.1, .5, fall) : ss(.55, 1, fall))) * (1 - ss(.5, .9, F.fin) * (i === WIN ? 0 : 1));
    el.style.cssText = `--c:${css(BAND[Math.floor(i / 19.2)])};--k:${dead};opacity:${o};visibility:${o < .01 ? 'hidden' : 'visible'};transform:translate(${x}px,${y - 19 + fall * fall * h * .5}px) rotate(${fall * (k % 2 ? 9 : -9)}deg)`;
  });
}

// ---------- effort slider ----------
const range = $('#range'); let tight = .38, tgt = .38;
const EA = [[0, 'Maybe. Pumps are often covered for two to five years.'], [30, 'Probably. Clause 2.3 gives the pump five years.'], [55, 'Yes. Five years from 3 May 2024. The missed service does not change that.'], [85, 'Yes, until 2 May 2029. Clause 4.2 limits the missed service to the casing. You pay the first €90, clause 5.1.']];
function setRange() { const v = +range.value, s = Math.exp(Math.log(600) * v / 100), T = s < 59.5 ? Math.round(s) + ' s' : (s >= 594 ? '10' : (s / 60).toFixed(1).replace('.0', '')) + ' min'; tgt = v / 100; range.parentNode.style.setProperty('--v', v + '%'); range.setAttribute('aria-valuetext', T); $('#tm').textContent = T; $('#ln').textContent = Math.round(12 + 84 * Math.pow(v / 100, 1.2)) + ' lines followed to the end'; const a = EA.filter(e => v >= e[0]).pop()[1]; if ($('#eans').textContent !== a) $('#eans').textContent = a; $$('#preset button').forEach((b, i, A) => { const on = v <= 45 ? i === 0 : v <= 82 ? i === 1 : i === 2; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); }
range.oninput = setRange; $$('#preset button').forEach(b => b.onclick = () => { range.value = b.dataset.v; setRange(); });

// ---------- claims ----------
const CL = [['coral', '2.3', 'The pump is covered for five years', 'Clause 2.3 names the compressor and the pump together.'], ['amber', '2.1', 'until 2 May 2029', 'You installed it on 3 May 2024. Five years end on 2 May 2029.'], ['blue', '4.2', 'The service you missed does not end that', 'Clause 4.2 takes away cover for the casing. It does not name the pump.'], ['pink', '5.1', 'You pay the first €90', 'One visit, one payment of €90. Parts are free.']];
const HL = { coral: '#ffd9d2', amber: '#ffe5a8', blue: '#d3e0ff', pink: '#ffd9ec' };
$('#claims').innerHTML = CL.map(([c, id, t], i) => `<a href="#c${id.replace('.', '')}" data-i="${i}" aria-describedby="c${id.replace('.', '')}" style="--h:${HL[c]}">${t}</a>`).reduce((a, b, i) => a + [', ', '. ', '. ', ''][i - 1] + b) + ' of the visit.';
$('#clauses').innerHTML = [['2.1', 'Cover starts on the day of installation.'], ['2.3', 'The compressor and the pump are covered for five years, parts and labour.'], ['4.2', 'If a yearly service is missed, cover for the casing ends.'], ['5.1', 'The owner pays the first €90 of each visit.'], ['6.4', 'Report a fault within 30 days after you find it.']].map(([n, t]) => `<li id="c${n.replace('.', '')}"><b>${n}</b><span>${t}</span></li>`).join('');
let act = 1, at = 9; const cb = $$('#claims a'); const pick = i => { if (i !== act) { act = i; at = 0; } cb.forEach((b, k) => b.classList.toggle('on', k === i)); $$('#clauses li').forEach(l => { const on = l.id === 'c' + CL[i][1].replace('.', ''); l.classList.toggle('on', on); l.style.setProperty('--h', HL[CL[i][0]]); }); $('#note').textContent = CL[i][3]; sewKey = ''; };
let sewKey = ''; cb.forEach((b, i) => { b.onpointerenter = b.onfocus = () => pick(i); b.onclick = e => { e.preventDefault(); pick(i); }; }); pick(1);
function sew(dt) {
  const box = $('#sew'), r = box.getBoundingClientRect(); if (r.top > innerHeight || r.bottom < 0) return; at += dt; const grow = still ? 1 : ss(0, 1, (innerHeight * .92 - r.top) / (innerHeight * .55)), k = [r.width | 0, r.height | 0, act, grow.toFixed(3), at < 1.4 && !still ? frame : 0, q].join(); if (k === sewKey) return; sewKey = k;
  const c = fit($('#c-sew'), r.width, r.height, Math.min(2, devicePixelRatio || 1)); $('#c-sew').style.cssText = `width:${r.width}px;height:${r.height}px`;
  const A = $('.answer').getBoundingClientRect(), S = $('.source').getBoundingClientRect(), m = innerWidth <= 760, wob = still ? 0 : Math.exp(-at * 4.2) * Math.sin(at * 34);
  const Y = CL.map((_, i) => { const l = [...cb[i].getClientRects()]; return l[l.length - 1].bottom - r.top - 14; }); for (let i = 1; i < 4; i++) Y[i] = Math.max(Y[i], Y[i - 1] + 26);
  [0, 1, 2, 3].sort((a, b) => (a === act) - (b === act)).forEach(i => {
    const on = i === act, [n, id] = CL[i], li = $('#c' + id.replace('.', '')).getBoundingClientRect(), y1 = li.top + li.height / 2 - r.top, w = on ? 11 : 5.5;
    // running stitch below the claim
    for (const l of cb[i].getClientRects()) { const y = l.bottom - r.top - l.height * .07, x0 = l.left - r.left + 4, L = l.width - 8, st = Math.max(12, L / Math.max(1, Math.round(L / 21))); for (let x = 0; x < L * grow - 2; x += st) rope(c, [[x0 + x + 2, y, 0], [x0 + x + st - 5, y, st - 7]], on ? 5.6 : 4.2, n, { shadow: 0 }); }
    let P; if (!m) { const a = [A.right - r.left, Y[i]], b = [S.left - r.left, y1], d = (b[0] - a[0]) * (on ? .9 : 1.5); P = [[a[0], a[1], d, (on ? wob * 170 : 0)], [b[0], b[1], d, (on ? wob * -170 : 0)]]; }
    else { const x = 40 + i * (r.width - 80) / 3, y0 = A.bottom - r.top, y2 = S.top - r.top; P = on ? [[x, y0, 0, 60], [18, y2 + 30, 0, 80 + wob * 60], [18, y1 - 22, 0, 40], [30, y1, 26, 6]] : [[x, y0, 0, 60], [x, y2, 0, 60]]; }
    rope(c, curve(P, 4), w, n, { to: grow }); const dot = (x, y, f) => { if (!f) return; c.beginPath(); c.arc(x, y, on ? 10 : 7, 0, 7); c.fillStyle = css(n); c.fill(); c.lineWidth = 1.8; c.strokeStyle = '#0a3022'; c.stroke(); c.beginPath(); c.arc(x, y, on ? 3.4 : 2.4, 0, 7); c.fillStyle = '#0a3022'; c.fill(); }; dot(P[0][0], P[0][1], 1); const e = P[P.length - 1]; dot(e[0], e[1], grow > .98);
  });
}

// ---------- string art cards ----------
const arts = $$('[data-art]').map(cv => { const a = { cv, k: 0, v: 0, last: '' }; cv.parentNode.addEventListener('pointermove', e => { const b = cv.getBoundingClientRect(); a.h = (e.clientX - b.left) / b.width; }); cv.parentNode.addEventListener('pointerleave', () => a.h = undefined); return a; });
function cards(dt) { for (const a of arts) { const b = a.cv.getBoundingClientRect(); if (b.bottom < -50 || b.top > innerHeight + 50) continue; const s = a.h ?? clamp((innerHeight - b.top) / (innerHeight + b.height)); a.k = still ? .5 : a.k + (s - a.k) * (1 - Math.exp(-dt * 5)); const k = a.k.toFixed(3) + b.width; if (k === a.last || a.last && arts.indexOf(a) % 2 !== frame % 2) continue; a.last = k; const c = fit(a.cv, b.width, b.height, Math.min(2, Math.max(1.25, devicePixelRatio || 1))); ART[a.cv.dataset.art](c, b.width, b.height, a.k); } }

// ---------- facts: the thread goes behind one sign and in front of the next ----------
const facts = $$('.fact').map((el, i) => { const a = document.createElement('canvas'), b = document.createElement('canvas'); a.ariaHidden = b.ariaHidden = 'true'; el.prepend(a); el.append(b); const s = el.querySelector('strong'), t = s.textContent; s.setAttribute('aria-label', t); s.innerHTML = [...t].map(c => `<span aria-hidden="true">${c === ' ' ? '&nbsp;' : c}</span>`).join(''); return { el, a, b, s, i, amp: 0, ph: 0, x: .5, last: '', py: 0 }; });
function factRows(dt) {
  for (const f of facts) {
    const r = f.el.getBoundingClientRect(); if (r.bottom < -80 || r.top > innerHeight + 80) continue; const w = r.width, sr = f.s.getBoundingClientRect(), y0 = sr.top - r.top + sr.height * .52, py = ptr.y - r.top - y0; if (ptr.on && !still && py * f.py < 0 && Math.abs(py - f.py) < 400) { f.amp = Math.min(34, 10 + Math.abs(py - f.py) * .6); f.ph = 0; f.x = clamp(ptr.x / w, .05, .95); } f.py = py;
    f.amp *= Math.exp(-dt * 2.4); f.ph += dt * 30; if (f.amp < .25) f.amp = 0; const g = still ? 1 : ss(0, 1, (innerHeight * 1.02 - r.top) / (innerHeight * .62)), k = [w, r.height, g.toFixed(3), f.amp ? frame : 0].join(); if (k === f.last || !f.amp && g < 1 && f.last && f.i % 2 !== frame % 2) continue; f.last = k;
    const R = f.i % 2, sag = r.height * .10, th = clamp(w * .0125, 8, 30), P = []; for (let i = 0; i <= 260; i++) { const u = i / 260, x = (R ? 1 - u : u) * (w + 40) - 20, X = clamp(x / w); const y = y0 + Math.sin(X * Math.PI * 3 + f.i * 1.3) * sag * (.6 + .4 * Math.sin(X * 5 + f.i)) + f.amp * Math.sin(f.ph) * (X < f.x ? Math.sin(X / f.x * Math.PI / 2) : Math.sin((1 - X) / (1 - f.x) * Math.PI / 2)); P.push([x, y, i ? P[i - 1][2] + Math.hypot(x - P[i - 1][0], y - P[i - 1][1]) : 0]); }
    const D = Math.min(1.25, devicePixelRatio || 1), n = f.el.dataset.c; rope(fit(f.a, w, r.height, D), P, th, n, { to: g }); const c = fit(f.b, w, r.height, D); c.save(); c.beginPath(); [...f.s.children].forEach((e, i) => { if (i % 2 === R || e.textContent.trim() === '') { const b = e.getBoundingClientRect(); c.rect(b.left - r.left, 0, b.width, r.height); } }); c.clip(); rope(c, P, th, n, { to: g, shadow: .5 }); c.restore();
  }
}

// ---------- seams: one thread that goes from section to section ----------
const ab = (e, x, y) => { const b = (typeof e === 'string' ? $(e) : e).getBoundingClientRect(); return [b.left + b.width * x, b.top + scrollY + b.height * y]; };
let seams = [], ax = 0, hbox = [0, 0];
function layout() {
  tagW = []; { const g = document.createRange(), H = $('.hero').getBoundingClientRect(); g.selectNodeContents($('h1')); const R = [...g.getClientRects()]; hbox = [Math.min(...R.map(r => r.top)) - H.top + 20, Math.max(...R.map(r => r.right))]; } $$('.seam').forEach(e => e.remove()); const w = innerWidth, m = w <= 760, fl = $('.field').getBoundingClientRect(), tx = geo(w, $('.stage').clientHeight).tx; ax = tx - fl.left; const rw = m ? 7 : clamp(w * .0092, 10, 22);
  const hb = ab('#think-wrap', 0, 0)[1], yc = geo(w, $('.stage').clientHeight).yc, gx = m ? 8 : w * .014, st = ab('#think-wrap', 0, 1)[1], ft = fl.top + scrollY, bx = tx + TILT * fl.height, fb = ft + fl.height, an = ab('.answer', .5, 0), so = ab('.source', .62, 1), ck = ab('.cloth', m ? .5 : .74, 0), cd = ab('.cards', .5, 1), f0 = facts[0].el.getBoundingClientRect(), fy = ab(facts[0].s, 0, .52)[1], fz = ab(facts[3].s, 0, .52)[1], fo = ab('#foot', 0, 0), wd = ab('#c-word', .5, 0), pr = ab('.phead', 0, 0), pb = ab('.phead', 0, 1), gm = $('.proof').clientWidth, pp = ab('.phead p', 0, 0)[0];
  const S = [['coral', [[gx, hb - 4, 0, 160], [gx, hb + yc * .80, 0, yc * .4], [-14, hb + yc, -40, 10]]],
    ['coral', [[tx, st - 6, 0, 60], [tx, ft + 3, 0, 60]]],
    ['coral', m ? [[Math.min(bx, w - 30), fb - 3, 0, 120], [w - 40, pr[1] - 70, -20, 80], [w - 11, pr[1] + 20, 0, 90], [w - 13, pb[1] - 50, 0, 120], [w * .74, an[1] + 2, 0, 90]] : [[bx, fb - 3, 0, 260], [pp - 30, pr[1] - 10, -w * .06, 150], [pp - 30 - w * .055, pb[1] + 18, -w * .16, 12], [an[0] + gm * .12, an[1] + 2, -10, 60]]],
    ['amber', [[so[0], so[1] - 2, 0, 160], [w * .52, (so[1] + ck[1]) / 2, -w * .3, 40], [ck[0], ck[1] + 3, 0, 160]]],
    ['coral', [[cd[0], cd[1] - 3, 0, 260], [w * .80, (cd[1] + fy) / 2 - 30, w * .34, 90], [w * .30, fy - f0.height * .52, -w * .5, 40], [-24, fy, -w * .12, f0.height * .5]]],
    ['pink', [[-24, fz, -60, 60], [w * .10, fo[1] - 90, w * .2, 130], [w * .62, fo[1] - 30, w * .4, 0], [w * .80, fo[1] + 4, 0, 90]]]];
  seams = S.map(([n, K]) => { const P = curve(K, 6), xs = P.map(p => p[0]), ys = P.map(p => p[1]), x0 = Math.max(0, Math.min(...xs) - 30), x1 = Math.min(document.documentElement.clientWidth, Math.max(...xs) + 30), y0 = Math.min(...ys), y1 = Math.max(...ys), cv = document.createElement('canvas'); cv.className = 'seam'; cv.ariaHidden = 'true'; cv.style.cssText = `left:${x0}px;top:${y0 - 12}px;width:${x1 - x0}px;height:${y1 - y0 + 24}px`; document.body.append(cv); return { cv, n, P: P.map(p => [p[0] - x0, p[1] - y0 + 12, p[2]]), w: x1 - x0, h: y1 - y0 + 24, y0, y1, rw, last: -1 }; });
  dirty = true; sewKey = ''; facts.forEach(f => f.last = '');
}
function seam() { for (const s of seams) { const a = scrollY, H = innerHeight; if (s.y1 < a - 200 || s.y0 > a + H + 200) continue; const p = still ? 1 : clamp((a + H * .80 - s.y0) / (s.y1 - s.y0)); if (Math.abs(p - s.last) < .0015 && !(p === 1 && s.last !== 1)) continue; if (s.last === 1 && p > .999) continue; s.last = p; rope(fit(s.cv, s.w, s.h, Math.min(1.75, devicePixelRatio || 1)), s.P, s.rw, s.n, { to: p, cap: p < 1 ? 'round' : 'butt' }); } }

// ---------- navigation ----------
const nav = $('#nav'), links = $$('#links a'), menu = $('.menu'); menu.onclick = () => { const o = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', o); }; links.forEach(l => l.addEventListener('click', () => { nav.classList.remove('open'); menu.setAttribute('aria-expanded', false); })); addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); menu.setAttribute('aria-expanded', false); menu.focus(); } });
const secs = [['#think-wrap', 0], ['#effort', 1], ['#proof', 2], ['#uses', 3], ['#facts', 4]].map(([s, i]) => [$(s), i]); let cur = -2;
function navi() { const D = document.documentElement; $('#prog').style.setProperty('--p', Math.max(.8, 100 * scrollY / Math.max(1, D.scrollHeight - innerHeight)).toFixed(2) + '%'); let c = -1; for (const [e, i] of secs) if (e.getBoundingClientRect().top < innerHeight * .45) c = i; if ($('#foot').getBoundingClientRect().top < innerHeight * .3) c = -1; if (c !== cur) { cur = c; links.forEach((l, i) => i === c ? l.setAttribute('aria-current', 'true') : l.removeAttribute('aria-current')); } }

// ---------- start ----------
document.fonts.load('500 40px Bric').then(() => document.fonts.load('700 40px Bric')).then(() => {
  puzzle(0); setRange(); tight = tgt; layout(); new ResizeObserver(() => layout()).observe($('#main'));
  scene('#c-hero', hero, () => ({ box: hbox }), true); scene('#c-fan', fan, () => F, true); scene('#c-weave', weave, () => ({ tight: +tight.toFixed(4), ax }), false); scene('#c-knit', knit, () => ({}), false); scene('#c-word', c => word(c, 'Skein', 'Bric'), () => ({}), true);
  let last = performance.now(), T = 0; const ds = []; window.__S = { scenes, F, get q() { return q; }, get act() { return act; }, get tight() { return tight; }, frames: 0 };
  const loop = now => {
    const raw = now - last, dt = Math.min(.05, raw / 1000); last = now; T += still ? 0 : dt; frame++; window.__S.frames = frame;
    if (!lockQ && raw < 200) { ds.push(raw); if (ds.length === 30) { const md = ds.sort((a, b) => a - b)[15]; if (md > 17.8 && q > .55) q = Math.max(.55, q * Math.min(.9, Math.sqrt(14 / md))); ds.length = 0; } }
    tight = still ? tgt : tight + (tgt - tight) * (1 - Math.exp(-dt * 6)); if (Math.abs(tgt - tight) < .0005) tight = tgt;
    stage(); if (scrollY < innerHeight) stepPuzzle(dt); navi(); seam(); sew(dt); cards(dt); factRows(dt); for (const s of scenes) s.step(T, dt); requestAnimationFrame(loop);
  }; requestAnimationFrame(loop); setTimeout(() => window.__ready = true, 100);
});
