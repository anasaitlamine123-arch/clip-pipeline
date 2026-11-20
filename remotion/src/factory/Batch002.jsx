import React from "react";
import { useCurrentFrame, interpolate, AbsoluteFill, Audio, staticFile, spring, useVideoConfig, Sequence } from "remotion";

// FACTORY batch 002: three original Shorts. No third-party footage. Every fact is checkable
// (see docs/batch-002-facts.md). Captions: large, lower-centre, no boxes. Title at top.

const BG = "#0b1020";
const YELLOW = "#ffd400";
const WHITE = "#ffffff";
// Impact is not installed on the Linux render runner: use a bold sans that is.
const FONT = "'Liberation Sans', 'DejaVu Sans', Arial, sans-serif";

const fade = (frame, from, to) =>
  interpolate(frame, [from, from + 8, to - 8, to], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

// Lower-centre caption, one line at a time.
const Caption = ({ lines }) => {
  const frame = useCurrentFrame();
  const active = lines.find((l) => frame >= l.from && frame < l.to);
  if (!active) return null;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 1180, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 92, color: WHITE, lineHeight: 1.05, textShadow: "0 6px 0 #000", opacity: fade(frame, active.from, active.to) }}>
      {active.text}
    </div>
  );
};

// Title at the top, always visible once it enters.
const Title = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 12 } });
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 160, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 84, color: YELLOW, transform: `scale(${0.8 + 0.2 * s})`, opacity: s, lineHeight: 1.05 }}>
      {text}
    </div>
  );
};

// Slow zoom on the whole frame: controlled, not frantic.
const Zoom = ({ children, from = 1, to = 1.08, dur }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, dur], [from, to], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ transform: `scale(${scale})` }}>{children}</AbsoluteFill>;
};

// ---------- 1. Banana: 18 s ----------
export const FactoryBanana = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: frame - 90, fps, config: { damping: 9 } });
  const count = Math.round(interpolate(frame, [300, 420], [0, 15], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Zoom dur={540}>
        <Audio src={staticFile("audio/tone-ding-high.wav")} startFrom={0} />
        <Title text="TA BANANE EST RADIOACTIVE" />
        <div style={{ position: "absolute", top: 380, width: "100%", textAlign: "center", fontSize: 420, transform: `scale(${Math.max(0, pop)})` }}>🍌</div>
        {frame >= 300 && (
          <div style={{ position: "absolute", top: 960, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 150, color: YELLOW }}>
            {count} Bq
          </div>
        )}
      </Zoom>
      <Caption lines={[
        { from: 30, to: 150, text: "Ouais. Pour de vrai." },
        { from: 150, to: 300, text: "Potassium 40, naturel." },
        { from: 300, to: 420, text: "Environ 15 becquerels." },
        { from: 420, to: 540, text: "Ton corps en a environ 4 000." },
      ]} />
    </AbsoluteFill>
  );
};

// ---------- 2. Silence: 15 s ----------
export const FactorySilence = () => {
  const frame = useCurrentFrame();
  const ring = interpolate(frame, [0, 90], [0, 900], { extrapolateRight: "clamp" });
  const ringOp = interpolate(frame, [0, 90], [0.9, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* Only one sound: the event at frame 0. After it, the video is silent on purpose. */}
      <Audio src={staticFile("audio/impact-heavy-hard.wav")} />
      <Title text="DANS L'ESPACE, PAS DE SON" />
      <div style={{ position: "absolute", top: 960 - ring / 2, left: 540 - ring / 2, width: ring, height: ring, borderRadius: "50%", border: "10px solid " + YELLOW, opacity: ringOp }} />
      {frame > 120 && (
        <div style={{ position: "absolute", top: 900, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 140, color: WHITE, opacity: interpolate(frame, [120, 150], [0, 1], { extrapolateRight: "clamp" }) }}>
          0 dB
        </div>
      )}
      <Caption lines={[
        { from: 20, to: 120, text: "Une explosion dans le vide." },
        { from: 120, to: 240, text: "Le son a besoin d'un milieu." },
        { from: 240, to: 330, text: "Air, eau, métal. Le vide n'en a pas." },
        { from: 330, to: 420, text: "Pourtant, les astronautes se parlent." },
        { from: 420, to: 540, text: "Ils se touchent le casque : le son passe par la matière." },
      ]} />
    </AbsoluteFill>
  );
};

// ---------- 3. Upside down: 16 s ----------
export const FactoryUpsideDown = () => {
  const frame = useCurrentFrame();
  const flip = interpolate(frame, [240, 330], [0, 180], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Sequence from={230}><Audio src={staticFile("audio/whoosh-medium-hard.wav")} /></Sequence>
      <Title text="TON CERVEAU REMET LE MONDE À L'ENDROIT" />
      <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 200, color: WHITE, transform: `rotate(${flip}deg)` }}>
        MONDE
      </div>
      <Caption lines={[
        { from: 20, to: 150, text: "L'image sur ta rétine est à l'envers." },
        { from: 150, to: 240, text: "Ton cerveau la corrige." },
        { from: 240, to: 360, text: "Tu ne vois jamais à l'envers." },
        { from: 360, to: 480, text: "Le cerveau fait le travail." },
      ]} />
    </AbsoluteFill>
  );
};
