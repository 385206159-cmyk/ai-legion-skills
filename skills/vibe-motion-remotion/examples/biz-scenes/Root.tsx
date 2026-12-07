import React from "react";
import { Composition } from "remotion";
import { WeChatService } from "./scenes/WeChatService";
import { SeoRank } from "./scenes/SeoRank";
import { GeoCite } from "./scenes/GeoCite";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="WeChatService"
        component={WeChatService}
        durationInFrames={250}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SeoRank"
        component={SeoRank}
        durationInFrames={165}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="GeoCite"
        component={GeoCite}
        durationInFrames={180}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
