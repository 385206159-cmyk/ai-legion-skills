import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';

export type CardTone = "good" | "warn" | "bad" | "neutral";

const TONE_COLOR: Record<CardTone, string> = {
  good: "#3FB97E",
  warn: "#E8B45C",
  bad: "#E5484D",
  neutral: "#5B7396",
};

export interface StatusItem {
  title: string;
  sub?: string;
  tone?: CardTone;
}

/**
 * 多状态卡错峰堆叠，主次高度区分（对应 v4 配方 11「警示/多状态卡」、12「总结卡主次高度」）。
 * 首张为主卡：更高、更亮；其余为次卡。逐张错峰 blur-rise 入场。纯确定性帧。
 */
export const StatusCardStack: React.FC<{
  items: StatusItem[];
  stagger?: number;
  width?: number;
}> = ({ items, stagger = 12, width = 900 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        gap: 28,
        fontFamily: FONT,
        padding: "0 90px",
      }}
    >
      {items.map((item, i) => {
        const local = frame - i * stagger;
        const progress = spring({
          frame: local,
          fps,
          config: { damping: 22, stiffness: 200, mass: 0.6 },
          durationInFrames: 16,
        });
        const blur = interpolate(local, [0, 11], [10, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });

        const primary = i === 0;
        const tone = TONE_COLOR[item.tone ?? "neutral"];
        const height = primary ? 196 : 132;

        return (
          <div
            key={i}
            style={{
              width,
              height,
              borderRadius: 20,
              background: primary
                ? `linear-gradient(90deg, ${tone}2E, rgba(255,255,255,0.05))`
                : "rgba(255,255,255,0.06)",
              border: `2px solid ${primary ? tone : "rgba(255,255,255,0.12)"}`,
              borderLeft: `10px solid ${tone}`,
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              padding: "0 40px",
              gap: primary ? 12 : 6,
              opacity: local < 0 ? 0 : progress,
              filter: `blur(${Math.max(blur, 0)}px)`,
              transform: `translateY(${(1 - progress) * 26}px) scale(${
                0.95 + progress * 0.05
              })`,
            }}
          >
            <div
              style={{
                fontSize: primary ? 46 : 36,
                fontWeight: 800,
                color: "#fff",
                letterSpacing: 1,
              }}
            >
              {item.title}
            </div>
            {item.sub && (
              <div
                style={{
                  fontSize: primary ? 28 : 24,
                  color: "rgba(255,255,255,0.55)",
                  letterSpacing: 0.5,
                }}
              >
                {item.sub}
              </div>
            )}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
