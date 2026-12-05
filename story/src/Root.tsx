import React from "react";
import { Composition } from "remotion";
import { BridgeShort as WobblyBase } from "./videos/wobbly/Bridge";
import { TOTAL, FPS } from "./videos/wobbly/story";
export const StoryRoot: React.FC = () => (
  <Composition id="WobblyBase" component={WobblyBase} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);
