// Named places on Nox. Every direction is a unit vector from the planet centre. el = height of the hole over the local horizon, az = turn around the hole direction.
import { V, basis, lookHole, HDIR, RP } from './vec.js'; const D = Math.PI / 180, km = 1000 / RP;
const Bb = lookHole(-9.3, 7, -6), L0 = V.norm(V.add(V.mul(Bb.u, Math.cos(4.5 * D)), Bb.f, Math.sin(4.5 * D)));
export const east = u => V.norm(V.cross(HDIR, u)), toHole = u => V.cross(u, east(u)); // local ground axes: toHole points at the hole
export const move = (u, f, e) => V.norm(V.add(V.add(u, toHole(u), f * km), east(u), e * km)); // f km towards the hole, e km to its right
export const SITE = { last: L0, lake: move(L0, -34, 46), coast: move(L0, -58, -30), canyon: move(L0, 6, -52), arches: move(L0, -30, -4), storm: move(L0, 44, 34) };
const Lh = V.norm(V.sub(Bb.f, V.mul(L0, V.dot(Bb.f, L0)))), Lr = V.cross(Lh, L0), at = (f, e) => V.norm(V.add(V.add(L0, Lh, f * km), Lr, e * km));
// volcanoes: direction, height km, foot radius km, crater radius km
export const VOLC = [[at(10.5, -1.0), .62, 1.5, .20], [at(17, -8.5), 1.7, 5.2, .42], [at(24, 3.0), 1.5, 4.6, .3], [at(13, 13.5), .8, 2.6, .25], [move(SITE.coast, 9, 5), 1.9, 5.5, .5], [move(SITE.storm, 16, -6), 2.4, 7, .6]];
// flat basins: direction, radius km, level km (below 0 = water or ice)
export const FLAT = [[at(.75, .02), .55, -.03], [at(2.0, .45), .5, -.03], [at(.1, -.2), .35, -.03], [SITE.lake, 11, -.05], [move(SITE.coast, 7, -4), 7, -.04]];
export const DARKLAVA = [SITE.coast, 16]; // region on the day side with many lava cracks
// storm eyes: two of them are placed where shot a needs them
const Ba = lookHole(-3.7, 9, 12); export const CAM_A = V.mul(V.add(V.mul(Ba.f, Math.cos(32.3 * D)), Ba.u, -Math.sin(32.3 * D)), -(RP + 174600)); export const BA = Ba, BB = Bb, LH = Lh, LR = Lr;
export const hit = (px, py) => { const f = 400 / Math.tan(25 * D), d = V.norm(V.add(V.add(V.mul(Ba.f, f), Ba.r, px - 640), Ba.u, 400 - py)), b = V.dot(CAM_A, d), c = V.dot(CAM_A, CAM_A) - RP * RP, q = b * b - c; return V.norm(V.add(CAM_A, d, q > 0 ? -b - Math.sqrt(q) : -b)); };
export const EYES = [[hit(548, 452), .20], [hit(815, 540), .24], [hit(960, 700), .14], [SITE.storm, .13], [V.norm([.3, .8, .5]), .3], [V.norm([-.2, -.8, .6]), .25]];
