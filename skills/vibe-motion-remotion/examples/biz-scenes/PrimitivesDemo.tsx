import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { StampSeal } from "./components/StampSeal";
import { StatusCardStack } from "./components/StatusCardStack";
import { CursorClick } from "./components/CursorClick";
import { RatingRow } from "./components/RatingRow";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';

const SEG = 75;

/**
 * P3 新增原语串场演示：印章落定 / 状态卡错峰 / 光标点击 / 评级归档。
 * 每段 75 帧（30fps ≈ 2.5s），深色底，便于在 Remotion Studio 逐段预览。
 */
export const PrimitivesDemo: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT,
        background:
          "radial-gradient(900px 900px at 50% 12%, #1A2233 0%, #0B0E13 62%, #07090C 100%)",
      }}
    >
      <Sequence from={0} durationInFrames={SEG}>
        <StampSeal label="已核验" sub="VERIFIED" tone="red" />
      </Sequence>

      <Sequence from={SEG} durationInFrames={SEG}>
        <StatusCardStack
          items={[
            { title: "官网已上线", sub: "首页收录 · 关键词前置", tone: "good" },
            { title: "移动端适配", sub: "竖屏浏览无错位", tone: "neutral" },
            { title: "加载待优化", sub: "首屏资源可再压缩", tone: "warn" },
          ]}
        />
      </Sequence>

      <Sequence from={SEG * 2} durationInFrames={SEG}>
        <CursorClick targetLabel="关注按钮" offText="未关注" onText="已关注" />
      </Sequence>

      <Sequence from={SEG * 3} durationInFrames={SEG}>
        <RatingRow label="综合评分" score={4} max={5} conclusion="推荐合作 · 交付达标" />
      </Sequence>
    </AbsoluteFill>
  );
};
