// Four fixed pictures. p, l: camera and target in the car frame (forward, up, right); s: place on the lane; v: speed; blur: shutter time.
export const SHOTS = {
  a: { w: 0, s: .115, v: 0, d: .9, p: [-3.0, .82, -2.5], l: [-.66, .52, -.22], fov: 39, blur: 0, paint: [.006, .034, .085], sun: { az: -62, alt: 46 }, tail: 1, lens: .004, set: { fogD: .0055, sun: [5.6, 5.3, 4.6], exp: 1.75 } },
  b: { w: 0, s: .712, v: 15, d: -1.0, p: [-5.0, 1.12, 2.75], l: [.9, .92, .95], fov: 50, blur: .006, paint: [.008, .038, .150], sun: { az: 16, alt: 33 }, tail: .8, lens: .003, set: { fogD: .0045, exp: 2.15, sun: [9.4, 8.6, 7.0] } },
  c: { w: 4, s: .955, v: 19, d: 1.25, p: [-7.3, 2.55, .15], l: [5, .75, .1], fov: 74, blur: .016, paint: [.012, .030, .110], tail: 1, trail: 1, lens: 0, sun: { az: 28, alt: 34 }, set: { fogD: .006, z: [.026, .042, .095], h: [.105, .145, .23], amb: 1.25, exp: 3.8 } },
  d: { w: 1, s: .93, v: 14, d: -.6, p: [4.45, 1.70, -2.95], l: [-.05, .62, .10], fov: 45, blur: .010, paint: [.60, .385, .014], sun: { az: -150, alt: 24 }, tail: 0, lens: .004, drift: .18, dust: 1 } };
