import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill, Audio, staticFile, spring } from "remotion";

// Batch 001: "Plie-la 42 fois". Theory only. Stack height is NOT to scale (labelled on screen).
const FOLD_START = 45;
const FOLD_END = 540;
const MOON_KM = 384400;
const PAPER_KM = Math.round((0.1 * Math.pow(2, 42)) / 1e6); // 0.1 mm * 2^42 in km ~ 439,805

export const PaperMoon = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const folds = Math.floor(interpolate(frame, [FOLD_START, FOLD_END], [0, 42], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const stackH = 40 + folds * 30; // schematic, not to scale
  const fadeOut = interpolate(frame, [durationInFrames - 15, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
  const intro = spring({ frame, fps, config: { damping: 9 } });
  const revealT = interpolate(frame, [560, 620], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const payoffT = interpolate(frame, [640, 680], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const showPractical = frame >= 210 && frame < 330;

  return (
    <AbsoluteFill style={{ background: "#0b1020", color: "white", fontFamily: "Impact", opacity: fadeOut, alignItems: "center", justifyContent: "flex-start", paddingTop: 140 }}>
      <Audio src={staticFile("audio/whoosh-medium-hard.wav")} />

      {frame < FOLD_START + 20 && (
        <div style={{ fontSize: 110, textAlign: "center", transform: `scale(${intro})`, lineHeight: 1.05 }}>
          PLIE-LA<br />42 FOIS.
        </div>
      )}

      {frame >= FOLD_START && frame < 560 && (
        <>
          <div style={{ fontSize: 150, color: "#ffd400", marginTop: 40 }}>{folds}</div>
          <div style={{ fontSize: 40, opacity: 0.7 }}>plis</div>
          <div style={{ position: "absolute", bottom: 300, width: 220, height: stackH, background: "#f4f1e8", borderRadius: 6 }} />
          <div style={{ position: "absolute", bottom: 240, fontSize: 30, opacity: 0.6 }}>schéma non à l'échelle</div>
        </>
      )}

      {showPractical && (
        <div style={{ position: "absolute", top: 900, fontSize: 64, color: "#ff3d6e", textAlign: "center" }}>
          EN PRATIQUE, ON N'Y ARRIVE PAS
        </div>
      )}

      {frame >= 560 && (
        <div style={{ position: "absolute", inset: 0, opacity: revealT }}>
          <div style={{ position: "absolute", top: 180, width: "100%", textAlign: "center", fontSize: 96 }}>
            ≈ {PAPER_KM.toLocaleString("fr-FR")} KM
          </div>
          <div style={{ position: "absolute", top: 900, width: "100%", textAlign: "center", fontSize: 72, color: "#ffd400" }}>
            LA LUNE EST À {MOON_KM.toLocaleString("fr-FR")} KM
          </div>
        </div>
      )}

      {frame >= 640 && (
        <div style={{ position: "absolute", top: 1300, width: "100%", textAlign: "center", fontSize: 60, opacity: payoffT, padding: "0 60px", boxSizing: "border-box" }}>
          EN THÉORIE, UNE FEUILLE PLIÉE 42 FOIS ATTEINT LA LUNE.
        </div>
      )}
    </AbsoluteFill>
  );
};
