import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";

const ACCENT = "#E8FF3A";
const INK = "#0B0C0F";

type Stat = { num: string; unit: string; label: string };

type Props = {
  kicker: string;
  title: string;
  sub: string;
  stats: Stat[];
  brand: string;
};

// 遮罩上推：外层裁切，内层从下往上顶出来
const MaskUp: React.FC<{
  progress: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ progress, children, style }) => (
  <span style={{ display: "inline-block", overflow: "hidden", ...style }}>
    <span
      style={{
        display: "inline-block",
        transform: `translateY(${(1 - progress) * 110}%)`,
        willChange: "transform",
      }}
    >
      {children}
    </span>
  </span>
);

export const Opener: React.FC<Props> = ({ kicker, title, sub, stats, brand }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // 0–0.6s 人像浮现 + 轻微推镜
  const bgIn = interpolate(frame, [0, 18], [0, 1], {
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const bgScale = interpolate(frame, [0, durationInFrames], [1.08, 1.0], {
    extrapolateRight: "clamp",
  });

  // 标题：第 6 帧起，0.55 秒内顶出来（对齐全网 0.6 秒出标题的规律）
  const titleSp = spring({ frame: frame - 6, fps, config: { damping: 18, mass: 0.6 } });
  const kickerSp = spring({ frame: frame - 2, fps, config: { damping: 20 } });

  // 副标题逐字
  const subChars = Array.from(sub);
  const subStart = 22;
  const subPer = 1.6;

  // 2.6s 一记横切（第 78 帧）
  const cut = interpolate(frame, [76, 84], [0, 1], { extrapolateRight: "clamp" });
  const wipeX = interpolate(frame, [76, 92], [-20, 120], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  // 三行要点错峰
  const rows = stats;
  const rowStart = 100;
  const rowGap = 12;

  // 数字冲击
  const punchFrame = 200;
  const punch = spring({ frame: frame - punchFrame, fps, config: { damping: 12, mass: 0.5 } });

  // 收尾
  const endIn = interpolate(frame, [durationInFrames - 50, durationInFrames - 20], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: INK, fontFamily: '"Microsoft YaHei", "PingFang SC", sans-serif' }}>
      {/* 人像层 */}
      <AbsoluteFill style={{ opacity: bgIn }}>
        <Img
          src={staticFile("anchor.jpg")}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${bgScale})`,
            filter: "saturate(0.92) contrast(1.04)",
          }}
        />
      </AbsoluteFill>

      {/* 顶部压黑渐变，保证文字可读 */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(11,12,15,0.92) 0%, rgba(11,12,15,0.55) 32%, rgba(11,12,15,0.15) 55%, rgba(11,12,15,0.96) 100%)",
        }}
      />

      {/* 横切白条 */}
      {cut > 0 && cut < 1 && (
        <AbsoluteFill
          style={{
            background: ACCENT,
            transform: `translateX(${wipeX}%) skewX(-12deg)`,
            opacity: 0.16,
          }}
        />
      )}

      {/* 内容 */}
      <AbsoluteFill style={{ padding: "120px 72px", display: "flex", flexDirection: "column" }}>
        {/* 眉标 */}
        <div
          style={{
            opacity: kickerSp,
            transform: `translateY(${(1 - kickerSp) * 18}px)`,
            fontSize: 30,
            letterSpacing: 8,
            color: ACCENT,
            fontWeight: 700,
          }}
        >
          {kicker}
        </div>

        {/* 主标题 */}
        <div style={{ marginTop: 26, color: "#fff", fontWeight: 900, fontSize: 96, lineHeight: 1.12 }}>
          <MaskUp progress={titleSp}>{title}</MaskUp>
        </div>

        {/* 副标题逐字 */}
        <div
          style={{
            marginTop: 30,
            fontSize: 40,
            color: "rgba(255,255,255,0.82)",
            letterSpacing: 2,
            fontWeight: 500,
          }}
        >
          {subChars.map((c, i) => {
            const p = interpolate(frame, [subStart + i * subPer, subStart + i * subPer + 6], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <span key={i} style={{ opacity: p }}>
                {c}
              </span>
            );
          })}
        </div>

        {/* 三行数据，错峰从右侧滑入 */}
        <div style={{ marginTop: "auto", display: "flex", flexDirection: "column", gap: 22 }}>
          {rows.map((r, i) => {
            const s = spring({
              frame: frame - (rowStart + i * rowGap),
              fps,
              config: { damping: 16, mass: 0.7 },
            });
            return (
              <div
                key={i}
                style={{
                  opacity: s,
                  transform: `translateX(${(1 - s) * 60}px)`,
                  display: "flex",
                  alignItems: "baseline",
                  gap: 18,
                  borderLeft: `6px solid ${ACCENT}`,
                  paddingLeft: 24,
                }}
              >
                <span style={{ color: "#fff", fontSize: 84, fontWeight: 900, letterSpacing: -2 }}>
                  {r.num}
                </span>
                <span style={{ color: ACCENT, fontSize: 34, fontWeight: 700 }}>{r.unit}</span>
                <span style={{ color: "rgba(255,255,255,0.72)", fontSize: 34 }}>{r.label}</span>
              </div>
            );
          })}
        </div>

        {/* 数字冲击：中段放大一次 */}
        <AbsoluteFill
          style={{
            alignItems: "center",
            justifyContent: "center",
            opacity: interpolate(frame, [punchFrame, punchFrame + 8, punchFrame + 34, punchFrame + 48], [0, 1, 1, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            }),
          }}
        >
          <div
            style={{
              color: "#fff",
              fontSize: 200,
              fontWeight: 900,
              letterSpacing: -8,
              transform: `scale(${interpolate(punch, [0, 1], [0.72, 1])})`,
            }}
          >
            {stats[0]?.num}
            <span style={{ fontSize: 80, color: ACCENT, marginLeft: 12 }}>{stats[0]?.unit}</span>
          </div>
        </AbsoluteFill>

        {/* 收尾 */}
        <div
          style={{
            position: "absolute",
            left: 72,
            right: 72,
            bottom: 96,
            opacity: endIn,
            transform: `translateY(${(1 - endIn) * 24}px)`,
            display: "flex",
            alignItems: "center",
            gap: 18,
          }}
        >
          <div style={{ width: 44, height: 6, background: ACCENT }} />
          <div style={{ color: "#fff", fontSize: 44, fontWeight: 800, letterSpacing: 6 }}>{brand}</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
