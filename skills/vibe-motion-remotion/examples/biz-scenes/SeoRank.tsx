import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing, spring } from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';
const GOLD = "#E8B45C";

const ROWS = 5;
const ROW_H = 132;
const LADDER_TOP = 760;

export const SeoRank: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const ease = Easing.bezier(0.22, 1, 0.36, 1);

  const rank = interpolate(frame, [22, 128], [14, 1], {
    easing: ease,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const rowProgress = interpolate(frame, [22, 128], [0, 1], {
    easing: ease,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const rowY = interpolate(rowProgress, [0, 1], [LADDER_TOP + (ROWS - 1) * ROW_H, LADDER_TOP]);

  const titleIn = spring({ frame, fps, config: { damping: 18, mass: 0.7, stiffness: 120 } });
  const badgeIn = spring({ frame: frame - 132, fps, config: { damping: 15, mass: 0.6, stiffness: 150 } });

  const sweepX = interpolate(frame, [30, 130], [-400, 1600], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT,
        background: "radial-gradient(900px 900px at 50% 12%, #1A2233 0%, #0B0E13 62%, #07090C 100%)",
      }}
    >
      <div
        style={{
          padding: "110px 90px 0",
          opacity: titleIn,
          transform: `translateY(${interpolate(titleIn, [0, 1], [24, 0])}px)`,
        }}
      >
        <div style={{ fontSize: 36, color: "rgba(255,255,255,0.5)", letterSpacing: 4 }}>百度搜索</div>
        <div style={{ fontSize: 76, fontWeight: 800, color: "#fff", marginTop: 16, letterSpacing: 2 }}>
          「富阳做网站」
        </div>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 22, marginTop: 54 }}>
          <div style={{ fontSize: 40, color: "rgba(255,255,255,0.7)", paddingBottom: 16 }}>排名</div>
          <div
            style={{
              fontSize: 168,
              fontWeight: 900,
              color: GOLD,
              lineHeight: 1,
              fontVariantNumeric: "tabular-nums",
              letterSpacing: -4,
            }}
          >
            第 {Math.round(rank)} 位
          </div>
        </div>
      </div>

      {/* 榜单 */}
      <div style={{ position: "absolute", top: LADDER_TOP - 120, left: 90, right: 90 }}>
        {Array.from({ length: ROWS }).map((_, i) => {
          const y = i * ROW_H;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                top: y,
                left: 0,
                right: 0,
                height: ROW_H - 24,
                display: "flex",
                alignItems: "center",
                gap: 26,
                opacity: 0.28,
              }}
            >
              <div
                style={{
                  width: 78,
                  height: 78,
                  borderRadius: 12,
                  border: "2px solid rgba(255,255,255,0.25)",
                  color: "rgba(255,255,255,0.6)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 38,
                  fontWeight: 700,
                }}
              >
                {i + 1}
              </div>
              <div
                style={{
                  flex: 1,
                  height: 78,
                  borderRadius: 10,
                  background: "rgba(255,255,255,0.06)",
                  display: "flex",
                  alignItems: "center",
                  paddingLeft: 30,
                  fontSize: 34,
                  color: "rgba(255,255,255,0.5)",
                }}
              >
                同行站点
              </div>
            </div>
          );
        })}

        {/* 我们的位次 */}
        <div
          style={{
            position: "absolute",
            top: rowY - (LADDER_TOP - 120),
            left: 0,
            right: 0,
            height: ROW_H - 24,
            display: "flex",
            alignItems: "center",
            gap: 26,
            overflow: "hidden",
          }}
        >
          <div
            style={{
              width: 78,
              height: 78,
              borderRadius: 12,
              background: GOLD,
              color: "#12161C",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 38,
              fontWeight: 900,
            }}
          >
            {Math.round(rank)}
          </div>
          <div
            style={{
              flex: 1,
              height: 78,
              borderRadius: 10,
              background: "linear-gradient(90deg, rgba(232,180,92,0.28), rgba(232,180,92,0.10))",
              border: `2px solid ${GOLD}`,
              display: "flex",
              alignItems: "center",
              paddingLeft: 30,
              position: "relative",
              overflow: "hidden",
            }}
          >
            <div style={{ fontSize: 40, fontWeight: 800, color: "#FFF6E4", letterSpacing: 1 }}>
              佑心宁容 · 官网
            </div>
            <div
              style={{
                position: "absolute",
                top: -20,
                bottom: -20,
                width: 180,
                left: sweepX,
                background:
                  "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.35) 50%, rgba(255,255,255,0) 100%)",
                transform: "rotate(12deg)",
              }}
            />
          </div>
        </div>
      </div>

      {/* 上升标签 */}
      <div
        style={{
          position: "absolute",
          top: LADDER_TOP + ROWS * ROW_H + 80,
          left: 90,
          opacity: Math.max(0, badgeIn),
          transform: `translateY(${interpolate(badgeIn, [0, 1], [20, 0])}px)`,
          display: "flex",
          alignItems: "center",
          gap: 18,
        }}
      >
        <div
          style={{
            background: GOLD,
            color: "#12161C",
            fontSize: 40,
            fontWeight: 900,
            padding: "18px 34px",
            borderRadius: 999,
          }}
        >
          ↑ 上升 13 位
        </div>
        <div style={{ fontSize: 34, color: "rgba(255,255,255,0.55)" }}>关键词前置 · 首页收录</div>
      </div>
    </AbsoluteFill>
  );
};
