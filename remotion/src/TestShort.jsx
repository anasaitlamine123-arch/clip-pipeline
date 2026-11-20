import React from "react";
import { useCurrentFrame, useVideoConfig, spring, interpolate, AbsoluteFill, Audio, staticFile } from "remotion";

const WORDS = ["REMOTION", "+ AI AGENTS", "= ONE-PROMPT", "SHORT"];
const COLORS = ["#ffffff", "#ffd400", "#ffffff", "#ff3d6e"];

export const TestShort = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const fadeOut = interpolate(frame, [durationInFrames - 15, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#1f3b8a", justifyContent: "center", alignItems: "center", fontFamily: "Impact", opacity: fadeOut }}>
      <Audio src={staticFile("audio/whoosh-medium-hard.wav")} />
      {WORDS.map((w, i) => {
        const s = spring({ frame: frame - i * 28, fps, config: { damping: 8 } }); // low damping = bounce, first word from frame 0
        return (
          <div key={w} style={{ fontSize: 130, color: COLORS[i], margin: "18px 0", transform: `scale(${s})`, opacity: Math.min(1, s * 3), textAlign: "center" }}>
            {w}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};