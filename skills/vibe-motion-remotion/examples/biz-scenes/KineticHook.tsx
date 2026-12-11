import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import {
  TwoLineScene,
  BigStatementScene,
  BenefitCard,
  FlashCut,
} from "../../upstream/remotion-kinetic-kit/shared";

/**
 * 业务样例：钩子 → 痛点 → 编号权益卡，串一条竖屏口播 B 面。
 * 上游原语来自 upstream/remotion-kinetic-kit（MIT）。
 *
 * 接入 Remotion 工程时：
 *  1. 依赖对齐 remotion 4.0.x / react 19；
 *  2. 在 Root.tsx 注册：1080×1920 / 30fps，durationInFrames 见下；
 *  3. 离线渲染前把上游 shared.tsx 里的 Google 字体换成本地 staticFile 字体；
 *  4. 音效组件如需使用，src 指向 /public 自备免版税素材，库内未捆绑音频。
 *
 * 确定性帧：本组件无 Math.random，状态全部由 Sequence 帧位与 props 决定。
 */

const HOOK = 60; // 2.0s
const PAIN = 50; // 1.67s
const BENEFIT = 50; // 1.67s

const BENEFITS = [
  "本地部署，数据不出内网",
  "代码可改，换文案重渲染即可",
  "零云端生图积分消耗",
];

export const KineticHook: React.FC = () => {
  return (
    <AbsoluteFill>
      <Sequence from={0} durationInFrames={HOOK}>
        <TwoLineScene line1="AI 客服接不住客户？" line2="问题可能出在演示层" />
      </Sequence>

      <Sequence from={HOOK} durationInFrames={PAIN}>
        <BigStatementScene>真人出镜成本高，抽卡视频文字又糊</BigStatementScene>
      </Sequence>

      {BENEFITS.map((text, i) => (
        <Sequence
          key={text}
          from={HOOK + PAIN + i * BENEFIT}
          durationInFrames={BENEFIT}
        >
          <BenefitCard text={text} index={i} total={BENEFITS.length} />
        </Sequence>
      ))}

      {/* 大节拍点的色彩脉冲擦除，不在每个小切镜都用 */}
      <FlashCut at={HOOK} />
      <FlashCut at={HOOK + PAIN} />
    </AbsoluteFill>
  );
};

// 总时长：HOOK + PAIN + BENEFIT * BENEFITS.length = 260 帧 ≈ 8.67s @30fps
export const KINETIC_HOOK_DURATION = HOOK + PAIN + BENEFIT * BENEFITS.length;
