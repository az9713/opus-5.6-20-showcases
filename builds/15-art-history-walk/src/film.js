// The recorded walk: input as a function of time. 30 pictures each second.
export const FILM = { fps: 30, dur: 126, s0: 1.2 };
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function script(t, man) { const w = 2 * Math.PI, look = (a, b, y) => y * ss(a, a + 1.2, t) * (1 - ss(b - 1.2, b, t)); return { f: t < .8 ? 0 : 1, u: .35 * Math.sin(t * .23), run: false, yaw: .05 * Math.sin(t * .21), pitch: .045 + .01 * Math.sin(t * .17) }; }
