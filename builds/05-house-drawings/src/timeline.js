// The film is a pure function of t (seconds). All times are here. World: feet, x east, y north, z up, ground at z = -1.5.
export const DUR = 30, FPS = 60, FRAMES = DUR * FPS;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, sm5 = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
export const SHEET = i => [(i % 3) * 155, -Math.floor(i / 3) * 107.5];
// sheet drawing: [start, end]
export const DRAW = [[.15, 6.3], [6.5, 9.7], [7.1, 10.0], [7.6, 10.5], [8.1, 10.9], [8.6, 11.3]];
// solid groups: start, spread over the house, rise time of one part
export const G = { base: [12.45, .5, 1], floor1: [12.6, .8, .9], ext1: [13.3, 1.3, .8], int1: [13.6, 1.3, .8], stair: [14.6, .6, .7], furn1: [14.5, 1.2, .5], door1i: [14.8, 1.1, .4],
  floor2: [16.7, .5, .9], ext2: [17.3, .8, .75], int2: [17.5, .8, .75], furn2: [18.0, .7, .5], door2: [18.1, .6, .4], chim: [21.0, 0, 1.1], site: [18.7, .6, .9], porch: [20.9, .5, .7],
  win1: [21.1, .7, .45], win2: [21.4, .7, .45], door1: [21.1, .7, .5], stone: [20.9, .7, .6], trim1: [21.2, .6, .6], trim2: [21.5, .5, .6], batt1: [21.4, .8, .6], batt2: [21.7, .7, .6], cedar: [22.0, .5, .5], ceil: [21.9, .5, .8], lamp: [23.4, .4, .3] };
export const ROOF = { roofW: 22.3, roofT: 22.45, roofG: 22.6, roofF: 22.95, roofR: 22.8, roofU: 23.1 }, ROOFD = 1.55;
export const FLOOR2 = [15.0, 16.9], ELEV = { 7: [18.1, 19.5, 20.7], 8: [18.35, 19.6, 20.8], 9: [18.5, 19.75, 20.95], 10: [18.65, 19.9, 21.1] }, SWEEP = [24.35, 26.7], LIT = [26.3, 28.0], FADE = [22.4, 24.6];
// camera keys: t, target, distance, azimuth (0 = from the south), elevation above the horizon, field of view
const K = [
  [0, [16, 30, 0], 88, 0, 90, 32], [1.6, [21, 30, 0], 97, 0, 90, 32], [3.9, [44, 28, 0], 140, 0, 90, 32], [5.6, [52, 28.6, 0], 157, 0, 90, 32], [6.5, [53, 28.4, 0], 160, 0, 90, 32],
  [9.2, [211, -28, 0], 484, 2, 75, 32], [11.5, [212, -29, 0], 488, 5, 68, 32],
  [13.4, [58, 24, 0], 172, 29, 40, 32], [15.6, [57, 24, 3], 166, 26, 36, 32], [17.6, [56, 25, 7], 160, 18, 33, 32], [19.7, [54, 20, 7], 190, 2, 33, 32], [21.4, [54, 24, 9], 162, -10, 25, 32], [23.6, [54, 25, 11], 146, -19, 25, 32], [26.2, [53, 24, 11], 139, -14, 20, 32], [28.6, [53, 22, 10.6], 136, -8.5, 17.5, 32], [30, [53, 22, 10.6], 134.5, -7.2, 17.2, 32]];
const F = K.map(k => [k[0], ...k[1], Math.log(k[2]), k[3], k[4], k[5]]);
export function cam(t) {                                                                 // monotone cubic: no overshoot
  t = clamp(t, 0, DUR); let i = 0; while (i < F.length - 2 && t > F[i + 1][0]) i++; const a = F[i], b = F[i + 1], h = b[0] - a[0], u = (t - a[0]) / h, o = [];
  const tan = (j, c) => { if (j === 0 || j === F.length - 1) return 0; const d0 = (F[j][c] - F[j - 1][c]) / (F[j][0] - F[j - 1][0]), d1 = (F[j + 1][c] - F[j][c]) / (F[j + 1][0] - F[j][0]); return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); };
  for (let c = 1; c < a.length; c++) { const u2 = u * u, u3 = u2 * u; o.push((2 * u3 - 3 * u2 + 1) * a[c] + (u3 - 2 * u2 + u) * h * tan(i, c) + (-2 * u3 + 3 * u2) * b[c] + (u3 - u2) * h * tan(i + 1, c)); }
  const [x, y, z, ld, az, el, fov] = o, d = Math.exp(ld), A = az * Math.PI / 180, E = Math.min(el, 89.95) * Math.PI / 180; return { target: [x, y, z], pos: [x + d * Math.cos(E) * Math.sin(A), y - d * Math.cos(E) * Math.cos(A), z + d * Math.sin(E)], fov, d };
}
// command line: time, command, text, value typed by the operator
export const CMD = [[0, 'LAYER', 'Current layer <0>:', 'A-WALL'], [.5, 'WALL', 'Next point or [Undo/Close]:', "21',14'"], [1.5, 'OFFSET', 'Distance between the two faces <0>:', '6'], [2.3, 'OPENING', 'Place on the south wall, sill 2\'-6", width:', "9'"], [3.2, 'INSERT', 'Block KISLAND-96X42, insertion point:', "62'-3 5/8\",37'-3 5/8\""], [4.1, 'LAYER', 'Current layer <A-WALL>:', 'A-DIMS'], [4.8, 'CHAIN DIM', 'Select the openings of one side:', '6 found'], [5.7, 'TAG', 'Door number <101>:', '101 ... 126'], [6.5, 'NEW SHEET', 'Sheet name:', 'A-102'], [7.4, 'PROJECT', 'Direction [Front/Rear/Left/Right/Top]:', 'All'], [8.6, 'SECTION', 'Cut plane at Y =', "37'"], [9.8, 'CHECK', '94 checks. Failed:', '0'], [11.2, 'ORBIT', 'Drag to turn the view.', ''], [12.5, 'EXTRUDE', 'Height of the walls <0>:', "10'"], [14.6, 'PLACE', 'Furniture and fixtures:', '50 found'], [15.1, 'MOVE', 'A-102 plan to elevation:', "+11'-4\""], [17.1, 'EXTRUDE', "Height of the walls <10'-0\">:", "9'"], [18.1, 'MOVE', 'Elevations to the four sides:', '4 found'], [19.5, 'ROTATE 3D', 'Angle about the ground line <0>:', '90'], [21.0, 'INFILL', 'Windows and doors from the schedules:', '59 found'], [22.3, 'ROOF', 'Pitch, main roof <6:12>:', '8:12'], [24.2, 'MATERIAL', 'Apply by layer from left to right:', 'Yes'], [26.3, 'LIGHTS', 'Interior and porch [On/Off]:', 'On'], [28.2, 'SAVE VIEW', 'Name:', 'QUAIL RIDGE, SOUTH']];
