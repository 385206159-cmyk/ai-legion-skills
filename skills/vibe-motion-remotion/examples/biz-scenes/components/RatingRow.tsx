import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  spring,
} from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';
const GOLD = "#E8B45C";
const OFF = "rgba(255,255,255,0.16)";

/**
 * 评级逐项落位 + 结论归档条（对应 v4 配方 9「评级落位与结论归档」）。
 * 评分段逐段错峰点亮，结论条在评级完成后滑入归档。纯确定性帧。
 */
export const RatingRow: React.FC<{
  label: string;
  score: number;
  max?: number;
  conclusion?: string;
  delay?: number;
}> = ({ label, score, max = 5, conclusion, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const lit = Math.max(0, Math.min(score, max));

  const conclusionIn = spring({
    frame: frame - delay - max * 6 - 8,
    fps,
    config: { damping: 20, stiffness: 170, mass: 0.7 },
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "flex-start",
        gap: 44,
        fontFamily: FONT,
        padding: "0 100px",
      }}
    >
      <div style={{ fontSize: 38, color: "rgba(255,255,255,0.55)", letterSpacing: 2 }}>
        {label}
      </div>

      {/* 评分段 */}
      <div style={{ display: "flex", gap: 16 }}>
        {Array.from({ length: max }).map((_, i) => {
          const local = frame - delay - i * 6;
          const p = spring({
            frame: local,
            fps,
            config: { damping: 16, stiffness: 190, mass: 0.6 },
            durationInFrames: 14,
          });
          const active = i < lit;
          return (
            <div
              key={i}
              style={{
                width: 96,
                height: 20,
                borderRadius: 10,
                background: active ? GOLD : OFF,
                opacity: local < 0 ? 0 : 0.35 + p * 0.65,
                transform: `scaleY(${0.4 + p * 0.6})`,
                boxShadow: active ? `0 0 18px ${GOLD}66` : "none",
              }}
            />
          );
        })}
      </div>

      {/* 结论归档条 */}
      {conclusion && (
        <div
          style={{
            alignSelf: "stretch",
            padding: "28px 36px",
            borderRadius: 18,
            background: "rgba(255,255,255,0.07)",
            border: `2px solid ${GOLD}`,
            display: "flex",
            alignItems: "center",
            gap: 18,
            opacity: conclusionIn,
            transform: `translateX(${(1 - conclusionIn) * 60}px)`,
          }}
        >
          <div style={{ width: 14, height: 14, borderRadius: "50%", background: GOLD }} />
          <div style={{ fontSize: 36, fontWeight: 800, color: "#FFF6E4", letterSpacing: 1 }}>
            {conclusion}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
