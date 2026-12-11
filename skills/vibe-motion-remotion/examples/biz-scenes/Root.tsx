import React from "react";
import { Composition } from "remotion";
import { WeChatService } from "./WeChatService";
import { SeoRank } from "./SeoRank";
import { GeoCite } from "./GeoCite";
import { PrimitivesDemo } from "./PrimitivesDemo";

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
      <Composition
        id="PrimitivesDemo"
        component={PrimitivesDemo}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
