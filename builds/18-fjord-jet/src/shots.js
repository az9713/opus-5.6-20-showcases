// fixed states that copy the camera of each reference frame. off and look: [forward, right, up] from the jet
export const SHOTS = {
  a: { th: 17.5, d: 'i50', y: 74, head: -6, pitch: 3, roll: -27, turn: -22, g: .95, thr: .75, ctl: [-.6, .3], fov: 50, off: [-10, -17, 7.5], look: [2.2, 0, .8], camRoll: 9 },
  b: { th: -67.2, d: 6, y: 41, head: 0, pitch: 3, roll: -34, turn: -26, g: .9, thr: .7, ctl: [-.5, .2], fov: 56, off: [-22, 1, 3.4], look: [18, -.8, 1.2], camRoll: 0 },
  c: { th: -44, d: 'o40', y: 5.6, head: 0, pitch: 1, roll: 27, turn: 16, g: .8, thr: .8, ctl: [.5, .1], fov: 46, off: [0, 17, 3.0], look: [1.2, 0, -.7], camRoll: 0 },
  d: { th: 45, d: 'i40', y: 2.9, head: 0, pitch: 1.5, roll: 3, turn: 0, g: .35, thr: .6, low: 1, ctl: [0, .1], fov: 46, off: [6.8, -14, 1.3], look: [-1.2, 0, -1.5], camRoll: 0 },
};
