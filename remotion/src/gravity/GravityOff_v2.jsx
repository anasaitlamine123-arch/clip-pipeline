import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import CAP from "./captions_v2.json"; // written by jobs/.../short-02/mix.py from the real voice timing

const FPS = 60;
const OFF = 1.5;        // gravity switches off
const LIFT = 14.0;      // you lift off (the one big moment)
const BACK = 18.5;      // gravity returns
const FALL = 3.5;       // seconds of fall (free fall from 45 m is about 3 s)
const HIT = BACK + FALL; // you land
const FINAL_T0 = 22.3;  // end card
const G = 9.8;
const sm = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
const pulse = (t, t0, a, k = 6) => (t > t0 ? a * Math.exp(-(t - t0) * k) : 0);

function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---- textures -----------------------------------------------------------------------------------
function makeWindowTexture(seed) {
  const r = rng(seed);
  const cv = document.createElement("canvas");
  cv.width = 512; cv.height = 512;
  const g = cv.getContext("2d");
  g.fillStyle = "#1a1830";
  g.fillRect(0, 0, 512, 512);
  const warm = ["#ffe7b0", "#ffd27a", "#ffb878"];
  const cool = ["#cfe6ff", "#9fd8ff", "#7fb8ff"];
  const neon = ["#ff7fb2", "#b77fff"];
  for (let y = 10; y < 512; y += 26) {
    for (let x = 8; x < 512; x += 22) {
      const roll = r();
      if (roll < 0.42) {
        const pool = roll < 0.22 ? warm : roll < 0.36 ? cool : neon;
        g.fillStyle = pool[Math.floor(r() * pool.length)];
        g.globalAlpha = 0.55 + r() * 0.45;
        g.fillRect(x, y, 13, 16);
        g.globalAlpha = 1;
      } else if (roll < 0.5) {
        g.fillStyle = "#0c0b18"; // closed blinds
        g.fillRect(x, y, 13, 16);
        g.fillStyle = "#26243e";
        for (let k = 0; k < 16; k += 4) g.fillRect(x, y + k, 13, 1);
      }
    }
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---- city ---------------------------------------------------------------------------------------
function Buildings() {
  const texs = useMemo(() => [makeWindowTexture(11), makeWindowTexture(23), makeWindowTexture(37)], []);
  const items = useMemo(() => {
    const r = rng(3);
    const out = [];
    for (const side of [-1, 1]) {
      for (let z = -70; z < 32; z += 4.2 + r() * 2.5) {
        if (z > -15 && z < -2) continue; // the cross street stays open
        const w = 6 + r() * 5, d = 7 + r() * 4;
        const h = 14 + r() * 40;
        const x = side * (6 + w / 2 + r() * 2);
        out.push({
          x, z, w, d, h, side,
          tex: Math.floor(r() * 3),
          roof: r() < 0.5,
          sign: r() < 0.35 ? ["#ff3d8b", "#27e0ff", "#ffb020", "#8a5cff"][Math.floor(r() * 4)] : null,
          signY: 4 + r() * Math.max(2, h * 0.4),
          balc: Math.floor(r() * 4),
        });
      }
    }
    return out;
  }, []);
  return (
    <group>
      {items.map((b, i) => {
        const tex = texs[b.tex].clone();
        tex.repeat.set(Math.max(1, Math.round(b.w / 2.5)), Math.max(1, Math.round(b.h / 4)));
        tex.needsUpdate = true;
        const faceRot = b.side < 0 ? Math.PI / 2 : -Math.PI / 2;
        const faceX = b.x - b.side * (b.w / 2 + 0.02);
        return (
          <group key={i}>
            <mesh position={[b.x, b.h / 2, b.z]}>
              <boxGeometry args={[b.w, b.h, b.d]} />
              <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={0.85}
                color="#22203a" roughness={0.85} />
            </mesh>
            {b.roof ? (
              <mesh position={[b.x, b.h + 0.8, b.z]}>
                <boxGeometry args={[b.w * 0.5, 1.6, b.d * 0.5]} />
                <meshStandardMaterial color="#15142a" />
              </mesh>
            ) : null}
            <mesh position={[b.x, b.h + 2.4, b.z]}>
              <cylinderGeometry args={[0.04, 0.04, 3.2, 6]} />
              <meshBasicMaterial color="#ff4040" />
            </mesh>
            {[...Array(b.balc)].map((_, k) => (
              <mesh key={k} position={[b.x - b.side * (b.w / 2 + 0.35), 4 + k * 6.2, b.z + (k % 2) * 1.6 - 0.8]}>
                <boxGeometry args={[0.7, 0.12, 1.6]} />
                <meshStandardMaterial color="#2c2a48" />
              </mesh>
            ))}
            {b.sign ? (
              <group position={[faceX, b.signY, b.z]} rotation={[0, faceRot, 0]}>
                <mesh>
                  <planeGeometry args={[2.2, 0.9]} />
                  <meshBasicMaterial color={b.sign} />
                </mesh>
              </group>
            ) : null}
          </group>
        );
      })}
    </group>
  );
}

function StreetLamps() {
  const lamps = [];
  for (let z = -56; z < 26; z += 14) for (const s of [-1, 1]) lamps.push({ x: s * 5.1, z: z + (s > 0 ? 3 : 0) });
  return (
    <group>
      {lamps.map((l, i) => (
        <group key={i} position={[l.x, 0, l.z]}>
          <mesh position={[0, 3.6, 0]}>
            <cylinderGeometry args={[0.07, 0.09, 7.2, 8]} />
            <meshStandardMaterial color="#1a1a28" />
          </mesh>
          <mesh position={[-l.x * 0.04, 7.3, 0]}>
            <boxGeometry args={[0.7, 0.14, 0.4]} />
            <meshBasicMaterial color="#ffe6b8" />
          </mesh>
        </group>
      ))}
    </group>
  );
}

// striped mast near the camera: its bands slide down the frame while you rise, so the lift reads as height, not as a tilt
function Mast() {
  return (
    <group position={[2.4, 0, -1.2]}>
      {[...Array(18)].map((_, i) => (
        <mesh key={i} position={[0, i + 0.5, 0]}>
          <cylinderGeometry args={[0.14, 0.14, 1, 10]} />
          <meshBasicMaterial color={i % 2 ? "#ffd91a" : "#e8e8ff"} />
        </mesh>
      ))}
    </group>
  );
}

function Ground() {
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -20]}>
        <planeGeometry args={[12, 160]} />
        <meshStandardMaterial color="#1b1936" roughness={0.18} metalness={0.35} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, -9]} position={[0, 0.001, -8]}>
        <planeGeometry args={[140, 9]} />
        <meshStandardMaterial color="#1b1936" roughness={0.18} metalness={0.35} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} rotation={[-Math.PI / 2, 0, 0]} position={[s * 7.5, 0.05, -20]}>
          <planeGeometry args={[4, 160]} />
          <meshStandardMaterial color="#2a2750" roughness={0.6} />
        </mesh>
      ))}
      {[-14.2, -2.6].map((z, k) =>
        [...Array(9)].map((_, i) => (
          <mesh key={`${k}${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[-4.4 + i * 1.1, 0.003, z]}>
            <planeGeometry args={[0.5, 1.6]} />
            <meshStandardMaterial color="#e2e0f4" emissive="#9d97cc" emissiveIntensity={0.35} roughness={0.5} />
          </mesh>
        )),
      )}
      {/* wet reflections of the lights */}
      {[[-1.5, -6, "#4a5cff"], [2.2, -18, "#ff7fb2"], [-2.5, 6, "#ffd27a"], [3.0, -1.5, "#8a7bff"], [-3.2, -9, "#27e0ff"]].map(([x, z, c], i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.004, z]}>
          <planeGeometry args={[2.8, 4.5]} />
          <meshBasicMaterial color={c} transparent opacity={0.12} depthWrite={false} />
        </mesh>
      ))}
      {/* low mist close to the road */}
      {[[-3, 6, 0.6], [4, -10, 0.9], [-6, -22, 1.1], [5, -28, 1.0]].map(([x, z, s], i) => (
        <mesh key={`m${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.4, z]}>
          <planeGeometry args={[10 * s, 10 * s]} />
          <meshBasicMaterial color="#5a5ab0" transparent opacity={0.06} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
}

// ---- people, frozen -----------------------------------------------------------------------------
function Person({ x, z, ry = 0, color = "#3a3f58", arm = "down", dark = false, scale = 1, umbrella = false, phone = false }) {
  const body = dark ? "#140f22" : color;
  const skin = dark ? "#140f22" : "#c9a58a";
  const legs = dark ? "#0e0a18" : "#20223a";
  const em = dark ? "#2a1f4a" : "#000000";
  const emI = dark ? 0.7 : 0;
  const mat = (c) => <meshStandardMaterial color={c} emissive={em} emissiveIntensity={emI} roughness={0.7} />;
  const armR = arm === "raised" ? -2.6 : arm === "phone" ? -1.2 : 0.12;
  return (
    <group position={[x, 0, z]} rotation={[0, ry, 0]} scale={[scale, scale, scale]}>
      <mesh position={[-0.12, 0.45, 0]}><boxGeometry args={[0.16, 0.9, 0.16]} />{mat(legs)}</mesh>
      <mesh position={[0.12, 0.45, 0]}><boxGeometry args={[0.16, 0.9, 0.16]} />{mat(legs)}</mesh>
      <mesh position={[0, 1.2, 0]}><boxGeometry args={[0.44, 0.62, 0.25]} />{mat(body)}</mesh>
      <mesh position={[0, 1.7, 0]}><sphereGeometry args={[0.14, 16, 12]} />{mat(skin)}</mesh>
      <group position={[-0.3, 1.45, 0]}>
        <mesh position={[0, -0.3, 0]}><boxGeometry args={[0.12, 0.6, 0.12]} />{mat(body)}</mesh>
      </group>
      <group position={[0.3, 1.45, 0]} rotation={[armR, 0, 0]}>
        <mesh position={[0, -0.3, 0]}><boxGeometry args={[0.12, 0.6, 0.12]} />{mat(body)}</mesh>
        {phone ? (
          <mesh position={[0, -0.66, 0.06]}><boxGeometry args={[0.1, 0.16, 0.02]} /><meshBasicMaterial color="#9fd8ff" /></mesh>
        ) : null}
      </group>
      {umbrella ? (
        <group position={[0.1, 2.05, 0.1]}>
          <mesh position={[0, 0.2, 0]}><coneGeometry args={[0.7, 0.35, 12]} /><meshStandardMaterial color="#1a1426" /></mesh>
          <mesh position={[0, -0.3, 0]}><cylinderGeometry args={[0.02, 0.02, 1.6, 6]} /><meshStandardMaterial color="#111" /></mesh>
        </group>
      ) : null}
    </group>
  );
}

function Crowd() {
  return (
    <group>
      <Person x={-4.6} z={-18} ry={0.3} color="#5b3a4a" />
      <Person x={-4.2} z={-19.6} ry={-0.4} color="#2d4a5c" arm="raised" />
      <Person x={5.1} z={-22} ry={-0.2} color="#6a5a2a" umbrella />
      <Person x={4.7} z={-14.5} ry={0.8} color="#3a3f58" phone />
      <Person x={-5.0} z={-4.5} ry={0.1} color="#7a2f4a" scale={1.04} />
      <Person x={4.9} z={2.5} ry={-0.6} color="#3f5a3a" umbrella />
      <Person x={-5.2} z={6.5} ry={0.5} color="#2a2a40" />
      <Person x={8.5} z={-9} ry={0.7} color="#5c3f7a" arm="raised" />
      <Person x={-6.8} z={-26} ry={1.2} color="#2b3d55" phone />
      <Person x={6.8} z={-31} ry={-1.0} color="#6b2f2f" umbrella />
      <Person x={-7.5} z={-11} ry={0.4} color="#3d4a2f" scale={0.95} />
      <Person x={7.3} z={-40} ry={0.2} color="#4a3a6b" />
      <Person x={-9.0} z={-36} ry={-0.3} color="#5c4a2a" umbrella />
      <Person x={2.6} z={-27} ry={1.6} color="#3a3f58" scale={0.92} phone />
    </group>
  );
}

// ---- parked cars and moving traffic -------------------------------------------------------------
function CarBody({ c, facing }) {
  return (
    <group>
      <mesh position={[0, 0.6, 0]}><boxGeometry args={[4.2, 1.05, 1.9]} /><meshStandardMaterial color={c} roughness={0.35} metalness={0.45} /></mesh>
      <mesh position={[0, 1.25, 0]}><boxGeometry args={[2.4, 0.6, 1.7]} /><meshStandardMaterial color="#0c0d18" roughness={0.2} /></mesh>
      <mesh position={[facing * 2.12, 0.62, 0.62]}><boxGeometry args={[0.06, 0.22, 0.4]} /><meshBasicMaterial color={facing > 0 ? "#fff1cc" : "#ff3050"} /></mesh>
      <mesh position={[facing * 2.12, 0.62, -0.62]}><boxGeometry args={[0.06, 0.22, 0.4]} /><meshBasicMaterial color={facing > 0 ? "#fff1cc" : "#ff3050"} /></mesh>
    </group>
  );
}

// ---- loose objects: sit, lift off one by one at zero g, all drop at once when gravity returns ------
const ramp = (l) => (l < 0 ? 0 : l < 0.6 ? (l * l) / 1.2 : l - 0.3); // soft start of the lift
const snapTo = (a, q) => (q ? Math.round(a / q) * q : a);

function looseAt(o, t) {
  const fly = (u) => ramp(Math.min(u, BACK) - o.tl); // seconds of zero-g flight so far
  const lf = fly(t);
  const yB = o.h + o.vy * fly(BACK);
  let x = o.x + (o.pre || 0) * Math.min(t, o.tl) + o.vx * lf;
  let z = o.z + o.vz * lf;
  let y = o.h + o.vy * lf;
  let a = [o.w[0] * lf, o.w[1] * lf, o.w[2] * lf];
  if (t > BACK) {
    const s = t - BACK;
    const sc = (o.vy + Math.sqrt(o.vy * o.vy + 2 * G * (yB - o.h))) / G; // time to reach the ground
    const u = Math.min(s, sc);
    x += o.vx * u; z += o.vz * u;
    a = a.map((v, k) => v + o.w[k] * u);
    y = yB + o.vy * u - 0.5 * G * u * u;
    if (s > sc) { // landed: one small bounce, then it settles flat
      const sb = s - sc, vb = 0.25 * (G * sc - o.vy);
      y = o.h + Math.max(0, vb * sb - 0.5 * G * sb * sb);
      const k = sm(sb / 0.3);
      a = a.map((v, i) => v + (snapTo(v, o.sn[i]) - v) * k);
    }
  }
  return { p: [x, y, z], r: [a[0], a[1] + (o.ry || 0), a[2]] };
}

const rr = rng(5);
const rn = (a, b) => a + (b - a) * rr();
const OBJS = [];
// cars: x is where the car is when it lifts (moving cars are already drifting at 6 m/s)
[[-3, -9.5, 6, "#4b1f2a", 1, 2.6], [2, -11.5, 6, "#1f2b4b", 1, 5.4], [4, -7, -6, "#3a3a3a", -1, 6.8], [-1, -13, 5, "#7a6a2a", 1, 9.0]]
  .forEach(([x, z, v, c, f, tl]) => OBJS.push({ kind: "car", c, f, x: x - v * tl, z, pre: v, tl, h: 0, vx: v * 0.25, vz: 0, vy: 0.3, w: [0.03, 0.2, -0.03], sn: [2 * Math.PI, 0, 2 * Math.PI] }));
[[-4.4, -40, "#2a3a55", 4.2], [-4.4, -30, "#55202a", 6.0], [4.4, -34, "#303030", 7.5], [-4.4, 14, "#3a4a30", 8.6], [4.4, 18, "#4a3a2a", 9.8]]
  .forEach(([x, z, c, tl]) => OBJS.push({ kind: "car", c, f: 1, ry: Math.PI / 2, x, z, tl, h: 0, vx: 0, vz: 0, vy: 0.3, w: [0.03, 0.12, 0.04], sn: [2 * Math.PI, 0, 2 * Math.PI] }));
const CRATE = ["#8a5a2a", "#c04a5a", "#3a8a9a", "#c9a23a", "#6a5acd"];
for (let i = 0; i < 18; i++) {
  const s = rn(0.5, 1.1);
  OBJS.push({
    kind: "crate", s, c: CRATE[i % 5], x: rn(-5, 5), z: rn(-6, -26), tl: 2.0 + i * 0.45, h: s / 2,
    vx: rn(-0.15, 0.15), vz: rn(-0.15, 0.15), vy: rn(0.35, 0.7),
    w: [rn(-0.9, 0.9), rn(-0.9, 0.9), rn(-0.9, 0.9)], sn: [Math.PI / 2, 0, Math.PI / 2],
  });
}

function Loose({ t }) {
  return (
    <group>
      {OBJS.map((o, i) => {
        const { p, r } = looseAt(o, t);
        return (
          <group key={i} position={p} rotation={r}>
            {o.kind === "car" ? <CarBody c={o.c} facing={o.f} /> : (
              <mesh>
                <boxGeometry args={[o.s, o.s, o.s]} />
                <meshStandardMaterial color={o.c} emissive={o.c} emissiveIntensity={0.3} roughness={0.6} />
              </mesh>
            )}
          </group>
        );
      })}
    </group>
  );
}

// ---- rain: falls, hangs as droplets from OFF to BACK, falls again ---------------------------------
const RAIN_N = 1500, RAIN_H = 30;
const fallen = (t) => { // metres fallen: 14 m/s until OFF, hangs, then accelerates up to 14 m/s
  const s = Math.max(0, t - BACK);
  return 14 * Math.min(t, OFF) + (s < 1.4286 ? 4.9 * s * s : 14 * s - 10);
};
function Rain({ t }) {
  const ref = useRef();
  const seeds = useMemo(() => {
    const r = rng(29);
    return Array.from({ length: RAIN_N }, () => [-13 + r() * 26, r() * RAIN_H, -40 + r() * 52, 0.4 + r() * 0.5]);
  }, []);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    const d = new THREE.Object3D();
    const stretch = t < OFF ? 1 : t >= BACK ? Math.min(1, 0.35 + (t - BACK) * 1.5) : 0.35;
    seeds.forEach(([x, y0, z, len], i) => {
      d.position.set(x, (((y0 - fallen(t)) % RAIN_H) + RAIN_H) % RAIN_H + 0.2, z);
      d.scale.set(1, (len / 0.4) * stretch, 1);
      d.updateMatrix();
      m.setMatrixAt(i, d.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  });
  return (
    <instancedMesh ref={ref} args={[null, null, RAIN_N]}>
      <boxGeometry args={[0.018, 0.4, 0.018]} />
      <meshBasicMaterial color="#c8d4ff" transparent opacity={0.4} />
    </instancedMesh>
  );
}

// ---- camera = you: drifts and turns, lifts off at LIFT, falls from BACK, lands at HIT ----------------
const KEYS = [ // t, pos x, pos z, look x, look y, look z (linear: the camera never stops)
  [0, 0, 7, 0, 1.6, -12], [4, 0.6, 5, -3, 2, -12], [9, -0.5, 3.5, 3, 2.5, -10], [14, 0, 2.5, 4, 3, -9],
  [16, 0.4, -1, 1.5, -2, -14], [BACK, 0.6, -3, 0, 0, -38], [HIT, 1, -9.5, 1, 1.2, -25], [27, 1.5, -10, 2, 1.0, -24],
];
function camAt(t) {
  let i = 0;
  while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const [a, b] = [KEYS[i], KEYS[i + 1]];
  const k = Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])));
  const v = a.map((x, j) => x + (b[j] - x) * k);
  const sway = t > OFF ? sm((t - OFF) / 1.5) : 0;
  let y = 1.7 + 0.05 * Math.sin(1.3 * t) * sway;
  if (t >= LIFT) y = 1.7 + 43.3 * sm((t - LIFT) / (BACK - LIFT));
  if (t >= BACK) y = 1.7 + 43.3 * (1 - Math.min(1, ((t - BACK) / FALL) ** 2));
  if (t >= HIT) y = 1.7 - 1.25 * sm((t - HIT) / 0.25);
  const shake = t >= HIT ? 0.3 * Math.exp(-(t - HIT) * 7) : t >= LIFT && t < LIFT + 0.6 ? 0.04 : 0;
  const roll = 0.07 * Math.sin(t) * sway
    + 0.35 * Math.sin(0.9 * (t - LIFT)) * sm((t - LIFT) / 3) * (1 - sm((t - BACK) / FALL))
    + 0.3 * sm((t - HIT) / 0.25);
  const fov = 62 + pulse(t, OFF, 5) + pulse(t, LIFT, 8) + 8 * sm((t - BACK) / FALL) * (t < HIT ? 1 : 0) + pulse(t, HIT, 8, 8);
  return {
    pos: [v[1] + 0.08 * Math.sin(0.7 * t) * sway + shake * Math.sin(t * 53), y + shake * Math.sin(t * 41), v[2]],
    look: [v[3], v[4], v[5]], roll, fov,
  };
}

function CameraRig({ t }) {
  const { camera } = useThree();
  const c = camAt(t);
  camera.fov = c.fov;
  camera.aspect = 1080 / 1920;
  camera.position.set(...c.pos);
  camera.up.set(Math.sin(c.roll), Math.cos(c.roll), 0);
  camera.lookAt(...c.look);
  camera.updateProjectionMatrix();
  return null;
}

function Lamps() {
  return (
    <>
      <pointLight position={[-4.6, 4.5, -4]} intensity={9} color="#ffd9a0" distance={20} />
      <pointLight position={[4.6, 4.5, -12]} intensity={7} color="#ff8fc4" distance={20} />
      <pointLight position={[-4.6, 4.5, -26]} intensity={6} color="#9fd8ff" distance={18} />
      <pointLight position={[4.6, 4.5, 12]} intensity={6} color="#ffc27a" distance={18} />
    </>
  );
}

function Scene({ t }) {
  const camY = camAt(t).pos[1];
  return (
    <>
      <color attach="background" args={["#070714"]} />
      <fog attach="fog" args={["#0c0c26", 10, 52 + 1.2 * camY]} />
      <ambientLight intensity={0.55} color="#9090e0" />
      <directionalLight position={[10, 30, 5]} intensity={0.6} color="#b0b8ff" />
      <Lamps />
      <Ground />
      <Buildings />
      <StreetLamps />
      <Mast />
      <Loose t={t} />
      <Crowd />
      <Rain t={t} />
      <CameraRig t={t} />
    </>
  );
}

// ---- overlays (text stays in x <= 940 and y <= 1600) ------------------------------------------------
const SERIF = "Georgia, 'Times New Roman', serif";
const CYAN = "#27e0ff";
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

function Caption({ t }) {
  const c = CAP.chunks.find((k) => t >= k.t0 - 0.03 && t < k.t1);
  if (!c || t >= FINAL_T0) return null;
  const age = t - c.t0;
  const pop = 1 + 0.06 * Math.max(0, 1 - age / 0.15);
  return (
    <div style={{
      position: "absolute", left: "8%", right: "15%", top: "64%", textAlign: "center", color: "#fff", fontFamily: SERIF,
      fontSize: 72, lineHeight: 1.2, textShadow: "0 3px 10px rgba(0,0,0,0.85)",
      opacity: interpolate(age, [-0.03, 0.02], [0, 1], CLAMP), transform: `scale(${pop})`,
    }}>
      {c.w.map((w, i) => (
        <span key={i} style={w.replace(/[^a-z]/gi, "").toLowerCase() === "float" ? { color: CYAN } : null}>{w}{" "}</span>
      ))}
    </div>
  );
}

function Fact({ t }) { // 9.8 m/s^2, spoken at 11.1 s
  const a = interpolate(t, [10.95, 11.15, 13.55, 13.8], [0, 1, 1, 0], CLAMP);
  if (a <= 0) return null;
  return (
    <div style={{
      position: "absolute", left: "8%", right: "15%", top: "33%", textAlign: "center", opacity: a, color: "#ffd91a",
      fontFamily: "Impact", fontSize: 170, textShadow: "0 6px 0 #0d0820", transform: `scale(${1 + 0.25 * Math.max(0, 1 - (t - 10.95) / 0.25)})`,
    }}>9.8 m/s²</div>
  );
}

function Hook({ t }) {
  const a = interpolate(t, [3.5, 3.9], [1, 0], CLAMP);
  const pop = 1 + 0.04 * Math.max(0, 1 - t / 0.4);
  return (
    <>
      <div style={{
        position: "absolute", left: 40, top: 260, background: "#ffd91a", color: "#140d26", borderRadius: 24,
        fontFamily: "Impact", fontSize: 60, padding: "6px 36px",
      }}>WHAT IF?</div>
      {a > 0 ? (
        <div style={{
          position: "absolute", left: "8%", right: "15%", top: 390, textAlign: "center", opacity: a,
          transform: `scale(${pop})`, color: "#fff", fontFamily: "Impact", fontSize: 150, lineHeight: 1.02,
          textShadow: "0 6px 0 #0d0820, 0 0 24px rgba(0,0,0,0.9)",
        }}>WHAT IF<br />GRAVITY<br />OFF</div>
      ) : null}
    </>
  );
}

function FinalCard({ t }) {
  if (t < FINAL_T0) return null;
  const a = interpolate(t, [FINAL_T0, FINAL_T0 + 0.6], [0, 1], CLAMP);
  const q = interpolate(t, [CAP.q0, CAP.q0 + 0.3], [0, 1], CLAMP);
  const b = interpolate(t, [CAP.tell0, CAP.tell0 + 0.3], [0, 1], CLAMP);
  const box = { position: "absolute", left: "8%", right: "15%", textAlign: "center" };
  return (
    <div style={{
      position: "absolute", inset: 0, background: `rgba(0,0,0,${0.4 * a})`, opacity: a,
      transform: `scale(${1 + 0.04 * Math.min(1, (t - FINAL_T0) / 4.5)})`,
    }}>
      <div style={{ ...box, top: "46%", opacity: q, color: "#ffd91a", fontFamily: "Impact", fontSize: 110, lineHeight: 1.08, textShadow: "0 5px 0 #0d0820" }}>
        WOULD YOU <span style={{ color: CYAN }}>FLOAT</span> OR FALL?
      </div>
      <div style={{ ...box, top: "68%", opacity: b, color: "#fff", fontFamily: "Impact", fontSize: 80, textShadow: "0 5px 0 #0d0820" }}>TELL ME BELOW.</div>
    </div>
  );
}

export const GravityOff = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / (fps || FPS);
  return (
    <AbsoluteFill style={{ background: "#070714" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + 0.07 * Math.max(0, (t - 21) / 6)})` }}>
        <ThreeCanvas width={width} height={height}>
          <Scene t={t} />
        </ThreeCanvas>
      </div>
      <Fact t={t} />
      <Caption t={t} />
      <Hook t={t} />
      <FinalCard t={t} />
    </AbsoluteFill>
  );
};
