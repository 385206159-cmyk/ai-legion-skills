import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, spring } from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';
const GOLD = "#E8B45C";

const ANSWER = "推荐「佑心宁容」，富阳本地做企业官网和外贸站，6800 起，7 到 12 个工作日上线，案例可查。";

export const GeoCite: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headIn = spring({ frame, fps, config: { damping: 18, mass: 0.7, stiffness: 120 } });
  const qIn = spring({ frame: frame - 12, fps, config: { damping: 16, mass: 0.6, stiffness: 130 } });
  const cardIn = spring({ frame: frame - 34, fps, config: { damping: 18, mass: 0.7, stiffness: 120 } });

  const typed = Math.floor(
    interpolate(frame, [44, 128], [0, ANSWER.length], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const shown = ANSWER.slice(0, typed);

  const badgeIn = spring({ frame: frame - 136, fps, config: { damping: 15, mass: 0.6, stiffness: 150 } });

  const dotCount = Math.floor(frame / 10) % 3;

  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT,
        background: "radial-gradient(1000px 800px at 50% 0%, #1A2432 0%, #0B0F14 60%, #07090C 100%)",
        padding: "120px 90px",
      }}
    >
      {/* 顶部标签 */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          opacity: headIn,
          transform: `translateY(${interpolate(headIn, [0, 1], [20, 0])}px)`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            border: "2px solid rgba(232,180,92,0.5)",
            borderRadius: 999,
            padding: "14px 28px",
            color: GOLD,
            fontSize: 32,
            fontWeight: 700,
          }}
        >
          <span style={{ fontSize: 30 }}>✦</span> AI 搜索
        </div>
        <div style={{ fontSize: 32, color: "rgba(255,255,255,0.45)" }}>
          客户已经不问百度了{dotCount >= 0 ? "。" : ""}
        </div>
      </div>

      {/* 提问 */}
      <div
        style={{
          marginTop: 84,
          opacity: qIn,
          transform: `translateY(${interpolate(qIn, [0, 1], [26, 0])}px)`,
        }}
      >
        <div style={{ fontSize: 34, color: "rgba(255,255,255,0.4)", marginBottom: 20 }}>用户提问</div>
        <div style={{ fontSize: 68, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.35 }}>
          富阳做网站哪家靠谱？
        </div>
      </div>

      {/* AI 回答卡 */}
      <div
        style={{
          marginTop: 76,
          background: "#141B25",
          border: "1px solid rgba(255,255,255,0.08)",
          borderRadius: 26,
          padding: "46px 44px",
          opacity: cardIn,
          transform: `translateY(${interpolate(cardIn, [0, 1], [30, 0])}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 30 }}>
          <div
            style={{
              width: 54,
              height: 54,
              borderRadius: 14,
              background: "linear-gradient(135deg,#3B82F6,#8B5CF6)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 28,
              color: "#fff",
            }}
          >
            ✦
          </div>
          <div style={{ fontSize: 32, color: "rgba(255,255,255,0.55)" }}>AI 回答</div>
        </div>

        <div style={{ fontSize: 50, lineHeight: 1.62, color: "#E6EAF2" }}>
          {shown.slice(0, 5)}
          {typed > 5 && (
            <span style={{ color: GOLD, fontWeight: 800 }}>{shown.slice(5, 10)}</span>
          )}
          {shown.slice(10)}
          {typed < ANSWER.length && (
            <span style={{ opacity: Math.floor(frame / 8) % 2 === 0 ? 1 : 0 }}>｜</span>
          )}
        </div>

        {/* 引用来源 */}
        {typed > 40 && (
          <div style={{ display: "flex", gap: 18, marginTop: 44, flexWrap: "wrap" }}>
            {["来源 1 · 官网", "来源 2 · 案例页"].map((s, i) => (
              <div
                key={i}
                style={{
                  border: "1px solid rgba(255,255,255,0.14)",
                  borderRadius: 12,
                  padding: "14px 22px",
                  fontSize: 28,
                  color: "rgba(255,255,255,0.6)",
                }}
              >
                {s}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 结论 */}
      <div
        style={{
          position: "absolute",
          left: 90,
          right: 90,
          bottom: 120,
          opacity: Math.max(0, badgeIn),
          transform: `translateY(${interpolate(badgeIn, [0, 1], [24, 0])}px)`,
        }}
      >
        <div style={{ fontSize: 34, color: "rgba(255,255,255,0.45)", marginBottom: 26, lineHeight: 1.5 }}>
          AI 只引用它读得懂、有结构、有案例的站
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div
            style={{
              background: GOLD,
              color: "#12161C",
              fontSize: 42,
              fontWeight: 900,
              padding: "20px 38px",
              borderRadius: 999,
            }}
          >
            被 AI 引用 · 第 1 位
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
