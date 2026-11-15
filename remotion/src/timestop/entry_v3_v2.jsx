import React from "react";
import { Composition, registerRoot } from "remotion";
import { TimeStopV3 } from "./TimeStopV3_v2.jsx";

registerRoot(() => (
  <Composition id="TimeStopV3" component={TimeStopV3} durationInFrames={1800} fps={60} width={1080} height={1920} />
));
