import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';

export type StampTone = "red" | "gold" | "green";

const TONE: Record<StampTone, { fg: string; soft: string }> = {
  red: { fg: "#E5484D", soft: "rgba(229,72,77,0.18)" },
  gold: { fg: "#E8B45C", soft: "rgba(232,180,92,0.18)" },
  green: { fg: "#3FB97E", soft: "rgba(63,185,126,0.18)" },
};

/**
 * 印章落定 + 双圈扩散反馈（对应 v4 配方 3「印章/核验落定」）。
 * 回弹落定后向外扩散两圈，表达"已确认 / 已归档"。纯确定性帧，无 Math.random。
 */
export const StampSeal: React.FC<{
  label?: string;
  sub?: string;
  tone?: StampTone;
  delay?: number;
  size?: number;
}> = ({ label = "已核验", sub = "VERIFIED", tone = "red", delay = 0, size = 360 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - delay;

  const stamp = spring({
    frame: local,
    fps,
    config: { damping: 12, stiffness: 170, mass: 0.85 },
    durationInFrames: 22,
  });

  const enter = interpolate(local, [0, 1], [1.55, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const rot = interpolate(local, [0, 1], [-14, -6], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const c = TONE[tone];

  // 落定后的两圈扩散：半径由内向外、透明度由强到弱
  const ring = (ringDelay: number) => {
    const rLocal = local - 14 - ringDelay;
    if (rLocal < 0) return { opacity: 0, scale: 0.4 };
    const p = interpolate(rLocal, [0, 26], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    return {
      opacity: interpolate(p, [0, 1], [0.55, 0]),
      scale: 0.5 + p * 1.1,
    };
  };
  const ring1 = ring(0);
  const ring2 = ring(7);

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT,
      }}
    >
      {/* 扩散环 */}
      {[ring1, ring2].map((r, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            width: size,
            height: size,
            borderRadius: "50%",
            border: `5px solid ${c.fg}`,
            opacity: r.opacity,
            transform: `scale(${r.scale})`,
            pointerEvents: "none",
          }}
        />
      ))}

      {/* 印章本体 */}
      <div
        style={{
          width: size,
          height: size,
          borderRadius: "50%",
          border: `9px solid ${c.fg}`,
          boxShadow: `inset 0 0 0 6px ${c.soft}`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          opacity: local < 0 ? 0 : stamp,
          transform: `scale(${enter}) rotate(${rot}deg)`,
          background: "rgba(255,255,255,0.04)",
        }}
      >
        <div
          style={{
            width: size * 0.62,
            height: size * 0.62,
            borderRadius: "50%",
            border: `2px solid ${c.fg}`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 10,
          }}
        >
          <div
            style={{
              color: c.fg,
              fontSize: size * 0.18,
              fontWeight: 900,
              letterSpacing: 4,
              lineHeight: 1,
            }}
          >
            {label}
          </div>
          <div
            style={{
              color: c.fg,
              fontSize: size * 0.07,
              fontWeight: 700,
              letterSpacing: 3,
              opacity: 0.75,
            }}
          >
            {sub}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
