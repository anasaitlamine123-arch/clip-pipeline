// Shared timeline for the "time stopped" scene. The 3D scene and the HUD both read these functions,
// so the distance shown on screen is the real distance between the camera and the figure.
export const FPS = 60;
export const DUR = 30;        // seconds
export const STOP_T = 1.0;    // everything moving (cars, rain) freezes here
export const NARR = [         // voice line starts / durations (measured with the whatif engine voice)
  { t: 0.35, d: 3.32 },
  { t: 4.17, d: 5.09 },
  { t: 9.66, d: 4.62 },
  { t: 14.78, d: 3.33 },
  { t: 18.61, d: 1.61 },
  { t: 20.62, d: 3.31 },
];
export const FINAL_T0 = 25.5; // "Time stopped. He didn't." card
export const RUN_T0 = 14.6;   // the camera starts to run
export const TURN_T = 22.0;   // the camera turns the corner
export const HIT_T = 23.9;    // he is already there

const smooth = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };

function keyed(keys, t) {
  if (t <= keys[0].t) return keys[0].v;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const k = smooth((t - a.t) / (b.t - a.t));
      return a.v.map((x, j) => x + (b.v[j] - x) * k);
    }
  }
  return keys[keys.length - 1].v;
}

const CAM_POS = [
  { t: 0, v: [0, 1.7, 7] },
  { t: 4, v: [0.4, 1.7, 5] },
  { t: 9, v: [0.2, 1.7, 3.5] },
  { t: RUN_T0, v: [0, 1.7, 2.5] },
  { t: 17, v: [0, 1.7, -1.5] },
  { t: 20.3, v: [0.2, 1.7, -4.5] },
  { t: TURN_T, v: [1.6, 1.7, -5.5] },
  { t: HIT_T, v: [2.1, 1.7, -5.9] },
  { t: 24.6, v: [1.3, 1.7, -5.2] },
  { t: 30, v: [1.3, 1.7, -5.2] },
];
const CAM_LOOK = [
  { t: 0, v: [0, 1.6, -12] },
  { t: 4, v: [-1.5, 1.5, -12] },
  { t: 9, v: [2.5, 1.4, -10] },
  { t: RUN_T0, v: [4, 1.5, -9] },
  { t: 17, v: [3.5, 1.3, -8.5] },
  { t: 20.3, v: [3.4, 1.3, -7.5] },
  { t: TURN_T, v: [3.3, 1.3, -6.2] },
  { t: HIT_T, v: [3.2, 1.3, -5.8] },
  { t: 30, v: [3.2, 1.3, -5.8] },
];
// the figure: waits, steps once, then closes in faster, stops at arm's length
const SIL = [
  { t: 0, v: [16, 0, -8] },
  { t: 13.0, v: [16, 0, -8] },
  { t: 13.6, v: [14.5, 0, -8] },
  { t: 14.6, v: [14.5, 0, -8] },
  { t: 20.5, v: [3.6, 0, -6.6] },
  { t: HIT_T, v: [3.2, 0, -5.8] },
  { t: 30, v: [3.2, 0, -5.8] },
];

export function camAt(t) {
  let shake = 0;
  if (t >= RUN_T0 && t < 20.3) shake = 0.05;
  else if (t >= 20.3 && t < TURN_T) shake = 0.03;
  const p = keyed(CAM_POS, t);
  const bob = t >= RUN_T0 && t < 20.3 ? 0.06 * Math.abs(Math.sin(t * 11)) : 0.02 * Math.sin(t * 6);
  return {
    pos: [p[0] + shake * Math.sin(t * 53), p[1] + bob + shake * Math.sin(t * 41), p[2]],
    look: keyed(CAM_LOOK, t),
  };
}

export function silAt(t) {
  const p = keyed(SIL, t);
  const moving = t >= 13.6 && t < 20.5;
  const bob = moving ? 0.05 * Math.abs(Math.sin(t * 9)) : 0;
  // a small hesitation just before he stops
  const hesitate = t >= 19.8 && t < 20.5 ? 0.12 * Math.sin((t - 19.8) * 20) : 0;
  return { pos: [p[0] + hesitate, p[1] + bob, p[2]], moving };
}

export function distanceM(t) {
  const c = camAt(t).pos, s = silAt(t).pos;
  return Math.hypot(c[0] - s[0], c[2] - s[2]);
}

export function hudState(t) {
  if (t < 13.0) return "SCANNING";
  if (t < RUN_T0) return "MOVEMENT DETECTED";
  return "APPROACHING";
}

// world time: objects use this clock, so they stop at STOP_T
export const worldT = (t) => Math.min(t, STOP_T);
