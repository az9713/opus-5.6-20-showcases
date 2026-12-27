// Single source for the scene, the captions, the soundtrack and the tests. No three.js import.
export const FPS = 30, DUR = 58, FRAMES = FPS * DUR;
export const BEAT = 60 / 105, P = 8 * BEAT;            // one step on each beat, 8 steps in each period
export const PERIODS = [
  { id: 'forest', title: 'Forest', date: '8 – 6 million years ago', ground: 'soil', src: 'https://humanorigins.si.edu/evidence/human-fossils/species/orrorin-tugenensis' },
  { id: 'edge', title: 'First steps on two legs', date: 'about 4.4 million years ago', ground: 'grass', src: 'https://humanorigins.si.edu/evidence/human-fossils/species/ardipithecus-ramidus' },
  { id: 'savanna', title: 'Savanna', date: '3.85 – 2.95 million years ago', ground: 'grass', src: 'https://humanorigins.si.edu/evidence/human-fossils/species/australopithecus-afarensis' },
  { id: 'shelter', title: 'Making fire', date: 'about 400,000 years ago', ground: 'gravel', src: 'https://www.nhm.ac.uk/discover/news/2025/december/earliest-fire-making-dating-back-400-000-years-unearthed-in-suffolk-england.html' },
  { id: 'cave', title: 'Cave paintings', date: '37,000 – 28,000 years ago', ground: 'gravel', src: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4855545' },
  { id: 'ice', title: 'Ice age', date: '26,500 – 19,000 years ago', ground: 'snow', src: 'https://www.usgs.gov/publications/last-glacial-maximum' },
  { id: 'fields', title: 'First fields', date: '11,000 – 10,000 years ago', ground: 'soil', src: 'https://www.journals.uchicago.edu/doi/10.1086/658367' },
  { id: 'cities', title: 'First cities', date: '3200 – 2500 BCE', ground: 'stone', src: 'https://www.metmuseum.org/essays/uruk-the-first-city' },
  { id: 'industry', title: 'Iron and gas light', date: '1779 – 1812', ground: 'stone', src: 'https://english-heritage.org.uk/visit/places/iron-bridge/history' },
  { id: 'night', title: 'City', date: 'today', ground: 'wet', src: '' },
  { id: 'launch', title: 'Launch site', date: '1961 – today', ground: 'metal', src: 'https://science.nasa.gov/resource/yuri-gagarin-first-human-in-space/' },
  { id: 'space', title: 'Space', date: '1965 – today', ground: 'none', src: 'https://www.nasa.gov/history/space-station-20th-spacewalking-history/' },
].map((p, i) => ({ ...p, i, t0: i * P, t1: i === 11 ? DUR : (i + 1) * P }));
export const CREDIT = ['Six Million Years of Walking', 'This is an artistic simplification.', 'Human evolution is a branching tree, not one line.'];
export const CREDIT_T = 53.2;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;
// rows: [u, {..}] with u in periods; missing fields keep the previous value
export function keyed(rows) {
  const full = []; let prev = {}; for (const [u, o] of rows) { prev = { ...prev, ...o }; full.push([u, prev]); }
  const names = Object.keys(prev);
  return u => {
    let i = 0; while (i < full.length - 2 && u > full[i + 1][0]) i++;
    const [a, A] = full[i], [b, B] = full[i + 1], k = sm(a, b, u), o = {};
    for (const n of names) { const p = A[n], q = B[n]; o[n] = Array.isArray(p) ? p.map((v, j) => lerp(v, q[j], k)) : lerp(p, q, k); } return o;
  };
}
