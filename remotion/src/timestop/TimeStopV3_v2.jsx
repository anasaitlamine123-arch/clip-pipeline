import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import {
  camAt, silAt, distanceM, hudState, worldT, FPS, NARR, FINAL_T0,
} from "./timeline.jsx";

const LINES = [
  "What if time stopped... but you weren't alone?",
  "Rain hangs in the air. Nobody moves. You can still breathe.",
  "Then you see him. Across the street. He just took a step.",
  "You run. The city stays frozen.",
  "His footsteps get faster.",
  "You turn the corner. He's already there.",
];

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

const MOVING = [
  { x0: -26, z: -10.5, v: 6, c: "#4b1f2a", f: 1 },
  { x0: -8, z: -10.5, v: 6, c: "#1f2b4b", f: 1 },
  { x0: 22, z: -10.5, v: -6, c: "#3a3a3a", f: -1 },
  { x0: -40, z: -10.5, v: 5, c: "#7a6a2a", f: 1 },
];
const PARKED = [
  { x: -4.4, z: -40, ry: 0, c: "#2a3a55" }, { x: -4.4, z: -30, ry: 0, c: "#55202a" },
  { x: 4.4, z: -34, ry: 0, c: "#303030" }, { x: -4.4, z: 14, ry: 0, c: "#3a4a30" },
  { x: 4.4, z: 18, ry: 0, c: "#4a3a2a" },
];

function Cars({ t }) {
  const wt = worldT(t);
  return (
    <group>
      {MOVING.map((c, i) => (
        <group key={`m${i}`} position={[c.x0 + c.v * wt, 0, c.z]}>
          <CarBody c={c.c} facing={c.v > 0 ? 1 : -1} />
        </group>
      ))}
      {PARKED.map((c, i) => (
        <group key={`p${i}`} position={[c.x, 0, c.z]} rotation={[0, Math.PI / 2, 0]}>
          <CarBody c={c.c} facing={1} />
        </group>
      ))}
    </group>
  );
}

// ---- rain: falls for one second, then hangs in the air ------------------------------------------
const RAIN_N = 900;
function Rain({ t }) {
  const ref = useRef();
  const seeds = useMemo(() => {
    const r = rng(29);
    return Array.from({ length: RAIN_N }, () => [
      -13 + r() * 26, r() * 12, -40 + r() * 52, 0.4 + r() * 0.5,
    ]);
  }, []);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    const d = new THREE.Object3D();
    const wt = worldT(t);
    seeds.forEach(([x, y0, z, len], i) => {
      const y = (((y0 - 14 * wt) % 12) + 12) % 12;
      d.position.set(x, y + 0.2, z);
      d.scale.set(1, len / 0.4, 1);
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

// ---- the figure ---------------------------------------------------------------------------------
function Figure({ t }) {
  const s = silAt(t);
  const c = camAt(t).pos;
  const glow = interpolate(t, [9.66, 13.0], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ry = Math.atan2(s.pos[0] - c[0], s.pos[2] - c[2]);
  return (
    <group>
      {/* violet rim light behind him, so the silhouette reads against the lit facades */}
      <pointLight position={[s.pos[0], 2.6, s.pos[2] - 1.2]} intensity={14 * glow} color="#9c8cff" distance={9} />
      <group position={[s.pos[0], s.pos[1], s.pos[2]]}>
        <group scale={[1.3, 1.3, 1.3]}>
          <Person x={0} z={0} ry={ry} dark />
        </group>
        <mesh position={[0, 1.3, -0.05]}>
          <planeGeometry args={[2.6, 3.8]} />
          <meshBasicMaterial color="#8a7bff" transparent opacity={0.12 * glow} depthWrite={false} />
        </mesh>
      </group>
    </group>
  );
}

// ---- camera -------------------------------------------------------------------------------------
function CameraRig({ t }) {
  const { camera } = useThree();
  const c = camAt(t);
  camera.fov = 62;
  camera.aspect = 1080 / 1920;
  camera.position.set(c.pos[0], c.pos[1], c.pos[2]);
  camera.lookAt(c.look[0], c.look[1], c.look[2]);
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
  return (
    <>
      <color attach="background" args={["#070714"]} />
      <fog attach="fog" args={["#0c0c26", 10, 52]} />
      <ambientLight intensity={0.55} color="#9090e0" />
      <directionalLight position={[10, 30, 5]} intensity={0.6} color="#b0b8ff" />
      <Lamps />
      <Ground />
      <Buildings />
      <StreetLamps />
      <Cars t={t} />
      <Crowd />
      <Rain t={t} />
      <Figure t={t} />
      <CameraRig t={t} />
    </>
  );
}

// ---- overlays -----------------------------------------------------------------------------------
const SERIF = "Georgia, 'Times New Roman', serif";

function Caption({ t }) {
  const i = NARR.findIndex((n) => t >= n.t - 0.05 && t < n.t + n.d + 0.2);
  if (i < 0) return null;
  const n = NARR[i];
  const a = interpolate(t, [n.t - 0.05, n.t + 0.12, n.t + n.d - 0.08, n.t + n.d + 0.2], [0, 1, 1, 0], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return (
    <div style={{
      position: "absolute", left: "8%", right: "15%", top: "64%", textAlign: "center",
      color: "#fff", fontFamily: SERIF, fontWeight: 400, fontSize: 66, lineHeight: 1.22,
      textShadow: "0 3px 10px rgba(0,0,0,0.85)", opacity: a,
    }}>
      {LINES[i]}
    </div>
  );
}

function Hud({ t }) {
  let d = Math.round(distanceM(t));
  for (let u = 0; u < t; u += 0.1) d = Math.min(d, Math.round(distanceM(u))); // never show a value above one already shown
  const state = hudState(t);
  const danger = state === "APPROACHING";
  return (
    <div style={{ position: "absolute", left: "6%", top: "44%", fontFamily: "Helvetica, Arial, sans-serif", color: "#fff" }}>
      <div style={{ fontSize: 26, letterSpacing: 3, opacity: 0.85 }}>DISTANCE TO UNKNOWN</div>
      <div style={{ fontSize: 110, fontWeight: 300, lineHeight: 1, textShadow: "0 3px 12px rgba(0,0,0,0.7)" }}>
        {d} m
      </div>
      <div style={{ fontSize: 24, letterSpacing: 3, marginTop: 10, color: danger ? "#ff6b8a" : "#9fd8ff" }}>
        {state}
      </div>
    </div>
  );
}

const Q_T0 = 26.0; // "Would you have run?" starts with the last voice line

function Hook({ t }) {
  const a = interpolate(t, [3.5, 3.9], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pop = 1 + 0.04 * Math.max(0, 1 - t / 0.4); // tiny settle in the first 0.4 s
  return (
    <>
      <div style={{
        position: "absolute", left: 40, top: 260, background: "#ffd91a", color: "#140d26", borderRadius: 24,
        fontFamily: "Impact", fontSize: 60, padding: "6px 36px",
      }}>WHAT IF?</div>
      {a > 0 ? (
        <div style={{
          position: "absolute", left: "8%", right: "8%", top: 390, textAlign: "center", opacity: a,
          transform: `scale(${pop})`, color: "#fff", fontFamily: "Impact", fontSize: 150, lineHeight: 1.02,
          textShadow: "0 6px 0 #0d0820, 0 0 24px rgba(0,0,0,0.9)",
        }}>WHAT IF<br />TIME<br />STOPPED...</div>
      ) : null}
    </>
  );
}

function FinalCard({ t }) {
  const a = interpolate(t, [FINAL_T0, FINAL_T0 + 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const q = interpolate(t, [Q_T0, Q_T0 + 0.3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (t < FINAL_T0) return null;
  return (
    <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${0.4 * a})`, opacity: a, transform: `scale(${1 + 0.04 * Math.min(1, (t - FINAL_T0) / 4.5)})` }}>
      <div style={{
        position: "absolute", left: "8%", right: "8%", top: "33%", color: "#fff", fontFamily: SERIF, fontSize: 84,
        textAlign: "center", lineHeight: 1.2,
      }}>Time stopped.<br />He didn't.</div>
      <div style={{
        position: "absolute", left: "8%", right: "15%", top: "58%", textAlign: "center", opacity: q,
        color: "#ffd91a", fontFamily: "Impact", fontSize: 96, textShadow: "0 5px 0 #0d0820",
      }}>WOULD YOU HAVE RUN?</div>
    </div>
  );
}

export const TimeStopV3 = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / (fps || FPS);
  return (
    <AbsoluteFill style={{ background: "#070714" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + 0.07 * Math.max(0, (t - 24) / 6)})` }}>
        <ThreeCanvas width={width} height={height}>
          <Scene t={t} />
        </ThreeCanvas>
      </div>
      {t < FINAL_T0 ? <Hud t={t} /> : null}
      {t < FINAL_T0 ? <Caption t={t} /> : null}
      <Hook t={t} />
      <FinalCard t={t} />
    </AbsoluteFill>
  );
};
