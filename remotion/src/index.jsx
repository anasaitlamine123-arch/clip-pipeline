import React from "react";
import { Composition, registerRoot, useCurrentFrame, AbsoluteFill } from "remotion";

import { TestShort } from "./TestShort.jsx";
import { FactoryBanana, FactorySilence, FactoryUpsideDown } from "./factory/Batch002.jsx";
import { TimeStop } from "./timestop/TimeStop.jsx";
import { TimeStopV2 } from "./timestop/TimeStopV2.jsx";
import { GravityOff } from "./gravity/GravityOff.jsx";
import { GravityOff as GravityOffV2 } from "./gravity/GravityOff_v2.jsx";
import { OceanDrain } from "./ocean/OceanDrain.jsx";
import { OceanDrainV2 } from "./ocean/OceanDrain_v2.jsx";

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
    <Composition id="FactoryBanana" component={FactoryBanana} durationInFrames={540} fps={30} width={1080} height={1920} />
    <Composition id="FactorySilence" component={FactorySilence} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="FactoryUpsideDown" component={FactoryUpsideDown} durationInFrames={480} fps={30} width={1080} height={1920} />
    <Composition id="TestShort" component={TestShort} durationInFrames={180} fps={30} width={1080} height={1920} />
    <Composition id="TimeStop" component={TimeStop} durationInFrames={1800} fps={60} width={1080} height={1920} />
    <Composition id="TimeStopV2" component={TimeStopV2} durationInFrames={1800} fps={60} width={1080} height={1920} />
    <Composition id="GravityOff" component={GravityOff} durationInFrames={1800} fps={60} width={1080} height={1920} />
    <Composition id="GravityOffV2" component={GravityOffV2} durationInFrames={1620} fps={60} width={1080} height={1920} />
    <Composition id="OceanDrain" component={OceanDrain} durationInFrames={900} fps={30} width={1080} height={1920} />
    <Composition id="OceanDrainV2" component={OceanDrainV2} durationInFrames={900} fps={30} width={1080} height={1920} />
  </>
);

registerRoot(Root);
