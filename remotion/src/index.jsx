import React from "react";
import { Composition, registerRoot, useCurrentFrame, AbsoluteFill } from "remotion";

import { TestShort } from "./TestShort.jsx";

const Test = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0b1020", color: "white", justifyContent: "center", alignItems: "center", fontSize: 96, fontFamily: "Impact" }}>
      <div>TEST {frame}</div>
    </AbsoluteFill>
  );
};

const Root = () => (
  <>
    <Composition id="Test" component={Test} durationInFrames={60} fps={30} width={1080} height={1920} />
    <Composition id="TestShort" component={TestShort} durationInFrames={180} fps={30} width={1080} height={1920} />
  </>
);

registerRoot(Root);
