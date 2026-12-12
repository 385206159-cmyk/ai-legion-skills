import React from "react";
import { Composition } from "remotion";
import { Opener } from "./Opener";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Opener"
      component={Opener}
      durationInFrames={450}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{
        kicker: "AI 本地化",
        title: "一个人，一支 AI 军团",
        sub: "不招人 · 不外包 · 全在本机",
        stats: [
          { num: "3", unit: "分钟", label: "出一版成片" },
          { num: "0", unit: "元", label: "云端算力费" },
          { num: "1", unit: "张卡", label: "跑完所有活" },
        ],
        brand: "佑心宁容",
      }}
    />
  );
};
