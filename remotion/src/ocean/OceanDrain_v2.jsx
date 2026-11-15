import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import NARR from "./narr.json"; // written by jobs/2026-11-15-deux-concepts/short-01/mix.py (voice timings)

const FPS = 30;
const K = 220; // metres of depth per world metre (visual compression, not to scale)
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const SERIF = "Georgia, 'Times New Roman', serif";
const CYAN = "#3fe8ff";

// ---- one timeline: the HUD number and the terrain under the camera come from the same curves ----
const DEPTH_KEYS = [[0, 0], [3.8, 60], [6, 200], [8.4, 900], [13.4, 2200], [16, 3000], [17.6, 3682], [18.4, 4300],
  [19.6, 7300], [20.4, 9500], [21, 10935], [40, 10935]]; // 3,000 m at 16 s (ding), 10,935 m at 21 s ("11 kilometers")
const WALK_KEYS = [[0, 0], [6, 15], [18, 78], [21.5, 106], [40, 162]]; // metres walked
function keyed(k, t) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) {
    if (t <= k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]);
  }
  return k[k.length - 1][1];
}
const soft = (k, t) => { let s = 0; for (let j = -3; j <= 3; j++) s += keyed(k, t + j * 0.1); return s / 7; }; // no kinks
const depthAt = (t) => soft(DEPTH_KEYS, t);
const walkAt = (t) => soft(WALK_KEYS, t);

const N = 32 * FPS;
const S = [], P = [];
for (let i = 0; i <= N; i++) { S.push(walkAt(i / FPS)); P.push(-depthAt(i / FPS) / K); }
function laneY(s) {
  if (s <= 0) return P[0];
  if (s >= S[N]) return P[N];
  let lo = 0, hi = N;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] <= s) lo = m; else hi = m; }
  return P[lo] + (P[hi] - P[lo]) * (s - S[lo]) / (S[hi] - S[lo] || 1);
}
const S_MAX = S[N];
const S_EDGE = walkAt(18.4); // where the ground falls into the trench

// ---- terrain -------------------------------------------------------------------------------------
const hash = (x, y) => {
  let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
const vnoise = (x, y) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function H(x, z) {
  const s = -z, ax = Math.abs(x);
  const dunes = (vnoise(x * 0.07, z * 0.07) - 0.5) * 7 * sm(1, 6, ax); // quiet lane under the camera
  const ripples = Math.sin(x * 0.9 + z * 0.35 + vnoise(x * 0.1, z * 0.1) * 6) * 0.17;
  const wall = 60 * sm(10, 34, ax) * sm(S_EDGE + 2, S_EDGE + 26, s);
  return laneY(s) + dunes + ripples + wall;
}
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

function Terrain() {
  const geo = useMemo(() => {
    const nx = 90, nz = 190, x0 = -56, dx = 1.25, z0 = 14, dz = -1.25;
    const pos = new Float32Array((nx + 1) * (nz + 1) * 3), col = new Float32Array(pos.length), idx = [];
    for (let j = 0; j <= nz; j++) {
      for (let i = 0; i <= nx; i++) {
        const x = x0 + i * dx, z = z0 + j * dz, y = H(x, z), o = (j * (nx + 1) + i) * 3;
        pos[o] = x; pos[o + 1] = y; pos[o + 2] = z;
        const grain = 0.72 + 0.28 * vnoise(x * 0.9, z * 0.9);
        const deep = 1 - 0.45 * sm(0, 1, -laneY(-z) * K / 11000);
        const rock = sm(10, 30, Math.abs(x)) * sm(S_EDGE, S_EDGE + 20, -z);
        col[o] = (0.6 * (1 - rock) + 0.62 * rock) * grain * deep;
        col[o + 1] = (0.52 * (1 - rock) + 0.64 * rock) * grain * deep;
        col[o + 2] = (0.38 * (1 - rock) + 0.72 * rock) * grain * deep;
        if (i < nx && j < nz) {
          const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
          idx.push(a, b, c, b, d, c);
        }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, []);
  return <mesh geometry={geo}><meshStandardMaterial vertexColors roughness={0.95} /></mesh>;
}

function Wreck() {
  const s = walkAt(10.5), x = -13, z = -s, y = H(x, z);
  const hull = <meshStandardMaterial color="#5a6678" roughness={0.8} metalness={0.2} emissive="#101a28" />;
  return (
    <group position={[x, y + 1.2, z]} rotation={[0, 0.5, 0.2]}>
      <mesh><boxGeometry args={[16, 3.6, 5]} />{hull}</mesh>
      <mesh position={[8.6, 0.5, 0]} rotation={[0, 0, -0.5]}><boxGeometry args={[3, 3, 3.6]} />{hull}</mesh>
      <mesh position={[-1, 4.5, 0]} rotation={[0, 0, -0.3]}><cylinderGeometry args={[0.18, 0.22, 8, 8]} />{hull}</mesh>
      <mesh position={[4, 3.5, 0]} rotation={[0, 0, 0.45]}><cylinderGeometry args={[0.15, 0.2, 6, 8]} />{hull}</mesh>
      <mesh position={[-4, 2.4, 0]}><boxGeometry args={[4, 1.6, 3.4]} />{hull}</mesh>
    </group>
  );
}

const SPIRES = [[2.5, 5], [4.6, -6], [8, 6], [13, -5], [15, 6], [17, -6], [22.6, -5], [24.6, 6], [26.6, -6], [28.4, 5]]; // [time we pass it, x]: relief every 2-4 s
function Spires() {
  return (
    <group>
      {SPIRES.map(([t, x], i) => {
        const z = -walkAt(t), h = 5 + (i % 3) * 2.5;
        return (
          <mesh key={i} position={[x, H(x, z) + h / 2 - 0.4, z]}>
            <coneGeometry args={[1.4 + (i % 2), h, 7]} />
            <meshStandardMaterial color="#7a7f8c" roughness={0.9} flatShading />
          </mesh>
        );
      })}
    </group>
  );
}

function Rocks() {
  const ref = useRef();
  const COUNT = 150;
  useLayoutEffect(() => {
    const r = rng(7), d = new THREE.Object3D();
    for (let i = 0; i < COUNT; i++) {
      const x = (r() < 0.5 ? -1 : 1) * (3 + r() * 22), z = -(4 + r() * (S_MAX + 30)), k = 0.4 + r() * 1.9;
      d.position.set(x, H(x, z) + k * 0.2, z);
      d.rotation.set(r() * 3, r() * 3, r() * 3);
      d.scale.set(k * (0.8 + r() * 0.8), k * (0.5 + r() * 0.5), k * (0.8 + r() * 0.8));
      d.updateMatrix();
      ref.current.setMatrixAt(i, d.matrix);
    }
    ref.current.instanceMatrix.needsUpdate = true;
  }, []);
  return (
    <instancedMesh ref={ref} args={[null, null, COUNT]}>
      <dodecahedronGeometry args={[1, 0]} />
      <meshStandardMaterial color="#5a5c66" roughness={0.9} />
    </instancedMesh>
  );
}

// glowing plankton drifting above the ground
function Glow({ t }) {
  const ref = useRef();
  const COUNT = 140;
  const seeds = useMemo(() => {
    const r = rng(11);
    return Array.from({ length: COUNT }, () => [(r() - 0.5) * 30, 4 + r() * (S_MAX + 20), 0.3 + r() * 6, r() * 6.28]);
  }, []);
  useLayoutEffect(() => {
    const d = new THREE.Object3D();
    seeds.forEach(([x, s, h, ph], i) => {
      d.position.set(x + Math.sin(t * 0.8 + ph) * 0.5, H(x, -s) + h + Math.sin(t * 1.1 + ph) * 0.4, -s);
      d.scale.setScalar(0.7 + 0.3 * Math.sin(t * 2 + ph));
      d.updateMatrix();
      ref.current.setMatrixAt(i, d.matrix);
    });
    ref.current.instanceMatrix.needsUpdate = true;
  });
  return (
    <instancedMesh ref={ref} args={[null, null, COUNT]}>
      <sphereGeometry args={[0.16, 8, 6]} />
      <meshBasicMaterial color="#5ff2ff" />
    </instancedMesh>
  );
}

// marine snow: tiny specks the camera walks through
function Snow({ t }) {
  const ref = useRef();
  const COUNT = 500;
  const seeds = useMemo(() => {
    const r = rng(23);
    return Array.from({ length: COUNT }, () => [(r() - 0.5) * 26, r() * (S_MAX + 20), r() * 6]);
  }, []);
  useLayoutEffect(() => {
    const d = new THREE.Object3D();
    seeds.forEach(([x, s, h], i) => {
      d.position.set(x, H(x, -s) + 0.2 + ((((h - 0.5 * t) % 6) + 6) % 6), -s);
      d.updateMatrix();
      ref.current.setMatrixAt(i, d.matrix);
    });
    ref.current.instanceMatrix.needsUpdate = true;
  });
  return (
    <instancedMesh ref={ref} args={[null, null, COUNT]}>
      <boxGeometry args={[0.04, 0.04, 0.04]} />
      <meshBasicMaterial color="#cfe6ff" transparent opacity={0.55} />
    </instancedMesh>
  );
}

// ---- camera: always walking forward, never still -----------------------------------------------
function camAt(t) {
  const walking = t >= 6;
  const cx = walking ? 0.18 * Math.sin(t * 2.6) : 0.1 * Math.sin(t * 1.2);
  const bob = walking ? 0.07 * Math.abs(Math.sin(t * 5.4)) : 0.02 * Math.sin(t * 3);
  const dip = 0.25 * Math.exp(-(((t - 6.1) / 0.14) ** 2)); // first step onto the seafloor
  const s = walkAt(t), cz = -s;
  const pos = [cx, H(cx, cz) + 1.7 + bob - dip, cz];
  const ls = s + 10;
  const look = [0.9 * Math.sin(t * 0.7), laneY(ls) + 0.2, -ls];
  return { pos, look };
}

function Rig({ t }) {
  const { camera } = useThree();
  const c = camAt(t);
  camera.fov = 62 - 5 * interpolate(t, [21, 29], [0, 1], CLAMP); // slow push-in while the counter is parked
  camera.aspect = 1080 / 1920;
  camera.position.set(...c.pos);
  camera.lookAt(...c.look);
  camera.updateProjectionMatrix();
  return <pointLight position={[c.pos[0], c.pos[1] + 1.5, c.pos[2] - 5]} intensity={40} color="#ffe9c4" distance={40} />;
}

function Scene({ t }) {
  return (
    <>
      <color attach="background" args={["#0a2236"]} />
      <fog attach="fog" args={["#0a2236", 10, 90]} />
      <ambientLight intensity={0.4} color="#5a78b0" />
      <directionalLight position={[-20, 40, -10]} intensity={0.9} color="#9ab8ff" />
      <Terrain />
      <Rocks />
      <Spires />
      <Wreck />
      <Glow t={t} />
      <Snow t={t} />
      <Rig t={t} />
    </>
  );
}

// ---- overlays ------------------------------------------------------------------------------------
function Caption({ t }) {
  let cur = null;
  for (const ch of NARR.chunks) if (t >= ch.t0 - 0.02 && t <= ch.t1 + 0.12) cur = ch;
  if (!cur || t >= NARR.finalT) return null;
  const age = t - cur.t0;
  const a = interpolate(age, [-0.02, 0.08], [0, 1], CLAMP) * interpolate(t, [cur.t1, cur.t1 + 0.12], [1, 0], CLAMP);
  const pop = 1 + 0.05 * Math.max(0, 1 - age / 0.15);
  return (
    <div style={{
      position: "absolute", left: "8%", right: "15%", top: "64%", textAlign: "center", color: "#fff",
      fontFamily: SERIF, fontSize: 66, lineHeight: 1.22, textShadow: "0 3px 10px rgba(0,0,0,0.9)",
      opacity: a, transform: `scale(${pop})`,
    }}>
      {cur.words.map((w, i) => (
        <span key={i} style={{ color: w.w.toLowerCase().replace(/[^a-z]/g, "") === "drained" ? CYAN : "#fff" }}>
          {w.w}{i < cur.words.length - 1 ? " " : ""}
        </span>
      ))}
    </div>
  );
}

function Hud({ t }) {
  const d = Math.round(depthAt(t));
  const label = t < 6 ? "SHORELINE" : t < 18.4 ? "DEPTH" : d < 6000 ? "DEEP OCEAN" : "MARIANA TRENCH";
  return (
    <div style={{ position: "absolute", left: "6%", top: "46%", fontFamily: "Helvetica, Arial, sans-serif", color: "#fff" }}>
      <div style={{ fontSize: 110, fontWeight: 300, lineHeight: 1, textShadow: "0 3px 12px rgba(0,0,0,0.7)" }}>
        {d.toLocaleString("en-US")} m
      </div>
      <div style={{ fontSize: 24, letterSpacing: 3, marginTop: 10, color: CYAN }}>{label}</div>
    </div>
  );
}

function Hook({ t }) {
  const a = interpolate(t, [3.2, 3.6], [1, 0], CLAMP);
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
        }}>OCEAN<br /><span style={{ color: CYAN }}>DRAINED</span></div>
      ) : null}
    </>
  );
}

function FinalCard({ t }) {
  const f = NARR.finalT;
  if (t < f) return null;
  const a = interpolate(t, [f, f + 0.4], [0, 1], CLAMP);
  const style = { position: "absolute", left: "8%", right: "15%", textAlign: "center", fontFamily: "Impact" };
  return (
    <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${0.4 * a})`, opacity: a }}>
      <div style={{ ...style, top: "59%", color: "#ffd91a", fontSize: 96, lineHeight: 1.02, textShadow: "0 5px 0 #0d0820" }}>
        WOULD YOU DARE<br />WALK TO THE<br />BOTTOM?
      </div>
      <div style={{ ...style, top: "79%", color: CYAN, fontSize: 64, textShadow: "0 4px 0 #0d0820" }}>COMMENT BELOW.</div>
    </div>
  );
}

export const OceanDrainV2 =() => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / (fps || FPS);
  const push = 1 + 0.06 * Math.max(0, (t - NARR.finalT) / (30 - NARR.finalT));
  return (
    <AbsoluteFill style={{ background: "#06111d" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${push})` }}>
        <ThreeCanvas width={width} height={height}>
          <Scene t={t} />
        </ThreeCanvas>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: "55%", bottom: 0, background: "linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.5))" }} />
      <Hud t={t} />
      <Caption t={t} />
      <Hook t={t} />
      <FinalCard t={t} />
    </AbsoluteFill>
  );
};
