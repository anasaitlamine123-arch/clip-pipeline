import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import {
  camAt, silAt, distanceM, hudState, worldT, FPS, STOP_T, NARR, FINAL_T0,
} from "./timeline.jsx";

const LINES = [
  "What if time stopped... but you weren't alone?",
  "Rain hangs in the air. Nobody moves. You can still breathe.",
  "Then you see him. Across the street. He just took a step.",
  "You run. The city stays frozen.",
  "His footsteps get faster.",
  "You turn the corner. He's already there.",
];

// deterministic random, so every frame and every render gives the same city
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

// ---- city -------------------------------------------------------------------------------------
function useWindowTexture() {
  return useMemo(() => {
    const r = rng(11);
    const cv = document.createElement("canvas");
    cv.width = 256; cv.height = 256;
    const g = cv.getContext("2d");
    g.fillStyle = "#15132a";
    g.fillRect(0, 0, 256, 256);
    const cols = ["#ffe7b0", "#ffd27a", "#cfe6ff", "#ff7fb2", "#7fd8ff"];
    for (let y = 8; y < 256; y += 20) {
      for (let x = 6; x < 256; x += 16) {
        if (r() < 0.55) {
          g.fillStyle = cols[Math.floor(r() * cols.length)];
          g.fillRect(x, y, 9, 12);
        }
      }
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, []);
}

function Buildings() {
  const tex = useWindowTexture();
  const items = useMemo(() => {
    const r = rng(3);
    const out = [];
    for (const side of [-1, 1]) {
      for (let z = -70; z < 32; z += 4.2 + r() * 2.5) {
        if (z > -15 && z < -2) continue; // the cross street stays open
        const w = 6 + r() * 5, d = 7 + r() * 4;
        const h = 14 + r() * 36;
        out.push({ x: side * (6 + w / 2 + r() * 2), z, w, d, h });
      }
    }
    return out;
  }, []);
  return (
    <group>
      {items.map((b, i) => (
        <mesh key={i} position={[b.x, b.h / 2, b.z]}>
          <boxGeometry args={[b.w, b.h, b.d]} />
          <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={0.75}
            color="#1b1a33" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
}

function Ground() {
  return (
    <group>
      {/* avenue and cross street */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -20]}>
        <planeGeometry args={[12, 160]} />
        <meshStandardMaterial color="#17152b" roughness={0.25} metalness={0.2} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, -9]} position={[0, 0.001, -8]}>
        <planeGeometry args={[140, 9]} />
        <meshStandardMaterial color="#17152b" roughness={0.25} metalness={0.2} />
      </mesh>
      {/* sidewalks */}
      {[-1, 1].map((s) => (
        <mesh key={s} rotation={[-Math.PI / 2, 0, 0]} position={[s * 7.5, 0.05, -20]}>
          <planeGeometry args={[4, 160]} />
          <meshStandardMaterial color="#26234a" roughness={0.6} />
        </mesh>
      ))}
      {/* zebra crossings */}
      {[-14.2, -2.6].map((z, k) =>
        [...Array(9)].map((_, i) => (
          <mesh key={`${k}${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[-4.4 + i * 1.1, 0.003, z]}>
            <planeGeometry args={[0.5, 1.6]} />
            <meshStandardMaterial color="#d8d6ee" emissive="#8f8ab8" emissiveIntensity={0.3} roughness={0.5} />
          </mesh>
        )),
      )}
      {/* puddle reflections */}
      {[[-1.5, -6], [2.2, -18], [-2.5, 6]].map(([x, z], i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.004, z]}>
          <planeGeometry args={[2.8, 4]} />
          <meshBasicMaterial color="#4a5cff" transparent opacity={0.13} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
}

// ---- people, frozen -----------------------------------------------------------------------------
function Person({ x, z, ry = 0, color = "#3a3f58", arm = "down", dark = false }) {
  const body = dark ? "#07060c" : color;
  const skin = dark ? "#07060c" : "#c9a58a";
  const legs = dark ? "#07060c" : "#20223a";
  const armR = arm === "raised" ? -2.6 : 0.12;
  return (
    <group position={[x, 0, z]} rotation={[0, ry, 0]}>
      <mesh position={[-0.12, 0.45, 0]}><boxGeometry args={[0.16, 0.9, 0.16]} /><meshStandardMaterial color={legs} /></mesh>
      <mesh position={[0.12, 0.45, 0]}><boxGeometry args={[0.16, 0.9, 0.16]} /><meshStandardMaterial color={legs} /></mesh>
      <mesh position={[0, 1.2, 0]}><boxGeometry args={[0.44, 0.62, 0.25]} /><meshStandardMaterial color={body} /></mesh>
      <mesh position={[0, 1.7, 0]}><sphereGeometry args={[0.14, 16, 12]} /><meshStandardMaterial color={skin} /></mesh>
      <group position={[-0.3, 1.45, 0]}>
        <mesh position={[0, -0.3, 0]}><boxGeometry args={[0.12, 0.6, 0.12]} /><meshStandardMaterial color={body} /></mesh>
      </group>
      <group position={[0.3, 1.45, 0]} rotation={[armR, 0, 0]}>
        <mesh position={[0, -0.3, 0]}><boxGeometry args={[0.12, 0.6, 0.12]} /><meshStandardMaterial color={body} /></mesh>
      </group>
    </group>
  );
}

function Crowd() {
  // frozen poses; the "raised" one is caught mid-gesture
  return (
    <group>
      <Person x={-4.6} z={-18} ry={0.3} color="#5b3a4a" />
      <Person x={-4.2} z={-19.6} ry={-0.4} color="#2d4a5c" arm="raised" />
      <Person x={5.1} z={-22} ry={-0.2} color="#6a5a2a" />
      <Person x={4.7} z={-14.5} ry={0.8} color="#3a3f58" />
      <Person x={-5.0} z={-4.5} ry={0.1} color="#7a2f4a" />
      <Person x={4.9} z={2.5} ry={-0.6} color="#3f5a3a" />
      <Person x={-5.2} z={6.5} ry={0.5} color="#2a2a40" />
      <Person x={8.5} z={-9} ry={0.7} color="#5c3f7a" arm="raised" />
    </group>
  );
}

// ---- cars: they drive until the time stops ------------------------------------------------------
const CARS = [
  { x0: -26, z: -10.5, v: 6, c: "#4b1f2a" },
  { x0: -8, z: -10.5, v: 6, c: "#1f2b4b" },
  { x0: 22, z: -10.5, v: -6, c: "#3a3a3a" },
  { x0: -40, z: -10.5, v: 5, c: "#7a6a2a" },
];

function Cars({ t }) {
  const wt = worldT(t);
  return (
    <group>
      {CARS.map((c, i) => {
        const x = c.x0 + c.v * wt;
        return (
          <group key={i} position={[x, 0, c.z]}>
            <mesh position={[0, 0.6, 0]}><boxGeometry args={[4.2, 1.1, 1.9]} /><meshStandardMaterial color={c.c} roughness={0.4} metalness={0.4} /></mesh>
            <mesh position={[0, 1.25, 0]}><boxGeometry args={[2.4, 0.6, 1.7]} /><meshStandardMaterial color="#0c0d18" /></mesh>
            <mesh position={[c.v > 0 ? 2.12 : -2.12, 0.6, 0.6]}><boxGeometry args={[0.05, 0.25, 0.4]} /><meshBasicMaterial color="#ffd9a0" /></mesh>
            <mesh position={[c.v > 0 ? 2.12 : -2.12, 0.6, -0.6]}><boxGeometry args={[0.05, 0.25, 0.4]} /><meshBasicMaterial color="#ffd9a0" /></mesh>
          </group>
        );
      })}
    </group>
  );
}

// ---- rain: falls for one second, then hangs in the air ------------------------------------------
const RAIN_N = 420;
function Rain({ t }) {
  const ref = useRef();
  const seeds = useMemo(() => {
    const r = rng(29);
    return Array.from({ length: RAIN_N }, () => [
      -13 + r() * 26, r() * 12, -40 + r() * 52,
    ]);
  }, []);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    const d = new THREE.Object3D();
    const wt = worldT(t);
    seeds.forEach(([x, y0, z], i) => {
      const y = (((y0 - 14 * wt) % 12) + 12) % 12;
      d.position.set(x, y + 0.2, z);
      d.updateMatrix();
      m.setMatrixAt(i, d.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  });
  return (
    <instancedMesh ref={ref} args={[null, null, RAIN_N]}>
      <boxGeometry args={[0.02, 0.4, 0.02]} />
      <meshBasicMaterial color="#cfd8ff" transparent opacity={0.45} />
    </instancedMesh>
  );
}

// ---- the figure ---------------------------------------------------------------------------------
function Figure({ t }) {
  const s = silAt(t);
  const glow = interpolate(t, [9.66, 13.0], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <group position={[s.pos[0], s.pos[1], s.pos[2]]}>
      <group scale={[1.3, 1.3, 1.3]}>
        <Person x={0} z={0} ry={Math.atan2(s.pos[0] - camAt(t).pos[0], s.pos[2] - camAt(t).pos[2])} dark />
      </group>
      {/* a cold halo: he separates from the frozen crowd */}
      <mesh position={[0, 1.3, -0.02]}>
        <planeGeometry args={[2.4, 3.6]} />
        <meshBasicMaterial color="#8a7bff" transparent opacity={0.14 * glow} depthWrite={false} />
      </mesh>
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

function Scene({ t }) {
  return (
    <>
      <color attach="background" args={["#070714"]} />
      <fog attach="fog" args={["#0a0a20", 12, 58]} />
      <ambientLight intensity={0.6} color="#9090e0" />
      <directionalLight position={[10, 30, 5]} intensity={0.7} color="#b0b8ff" />
      <pointLight position={[-3.5, 3.5, -4]} intensity={7} color="#ffd9a0" distance={18} />
      <pointLight position={[3.5, 3.5, -12]} intensity={5} color="#ff8fc4" distance={18} />
      <Ground />
      <Buildings />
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
      position: "absolute", left: "8%", right: "8%", top: "64%", textAlign: "center",
      color: "#fff", fontFamily: SERIF, fontWeight: 400, fontSize: 60, lineHeight: 1.22,
      textShadow: "0 3px 10px rgba(0,0,0,0.85)", opacity: a,
    }}>
      {LINES[i]}
    </div>
  );
}

function Hud({ t }) {
  const d = Math.round(distanceM(t));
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

function FinalCard({ t }) {
  const a = interpolate(t, [FINAL_T0, FINAL_T0 + 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = interpolate(t, [29.3, 30], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (t < FINAL_T0) return null;
  return (
    <div style={{
      position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center",
      background: `rgba(0,0,0,${1 - out})`, opacity: a,
    }}>
      <div style={{ color: "#fff", fontFamily: SERIF, fontSize: 84, textAlign: "center", lineHeight: 1.2 }}>
        Time stopped.<br />He didn't.
      </div>
    </div>
  );
}

export const TimeStop = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / (fps || FPS);
  return (
    <AbsoluteFill style={{ background: "#070714" }}>
      <ThreeCanvas width={width} height={height}>
        <Scene t={t} />
      </ThreeCanvas>
      {t < FINAL_T0 ? <Hud t={t} /> : null}
      <Caption t={t} />
      <FinalCard t={t} />
    </AbsoluteFill>
  );
};
