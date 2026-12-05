import React from "react";
import { Composition } from "remotion";
import { BridgeShort as WobblyBase } from "./videos/wobbly/Bridge";
import { TOTAL, FPS } from "./videos/wobbly/story";
import { BridgeShort as EngineShort } from "./videos/engine/Bridge";
import { TOTAL as ENGINE_TOTAL } from "./videos/engine/story";
export const StoryRoot: React.FC = () => (
  <>
    <Composition id="WobblyBase" component={WobblyBase} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="EngineShort" component={EngineShort} durationInFrames={ENGINE_TOTAL} fps={30} width={1080} height={1920} />
  </>
);
