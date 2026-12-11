import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
  Easing,
} from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';
const ACCENT = "#3B82F6";

/**
 * 光标移动 + 点击脉冲 + 按钮状态切换（对应 v4 配方 13「光标点击与关注状态切换」）。
 * 光标从左下滑到目标按钮，点击帧起扩散环，按钮由未激活态翻到激活态。纯确定性帧。
 */
export const CursorClick: React.FC<{
  targetLabel?: string;
  offText: string;
  onText: string;
  delay?: number;
}> = ({ targetLabel = "目标按钮", offText, onText, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const moveStart = delay + 6;
  const moveEnd = moveStart + 28;
  const click = moveEnd;

  const easing = Easing.bezier(0.22, 1, 0.36, 1);

  // 光标轨迹：左下 -> 按钮左上
  const cursorX = interpolate(frame, [moveStart, moveEnd], [180, 500], {
    easing,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cursorY = interpolate(frame, [moveStart, moveEnd], [1500, 880], {
    easing,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const clicked = frame >= click;
  const toggle = spring({
    frame: frame - click,
    fps,
    config: { damping: 18, stiffness: 160, mass: 0.6 },
  });

  // 点击脉冲环
  const pulseLocal = frame - click;
  const pulse = interpolate(pulseLocal, [0, 22], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <div
        style={{
          position: "absolute",
          top: 800,
          left: "50%",
          transform: "translateX(-50%)",
          width: 600,
          padding: "34px 44px",
          borderRadius: 22,
          background: clicked
            ? `linear-gradient(90deg, ${ACCENT}33, rgba(255,255,255,0.05))`
            : "rgba(255,255,255,0.06)",
          border: `2px solid ${clicked ? ACCENT : "rgba(255,255,255,0.18)"}`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 14,
        }}
      >
        <div style={{ fontSize: 30, color: "rgba(255,255,255,0.5)", letterSpacing: 2 }}>
          {targetLabel}
        </div>
        <div
          style={{
            fontSize: 44,
            fontWeight: 800,
            color: clicked ? "#fff" : "rgba(255,255,255,0.45)",
            transform: `scale(${0.96 + toggle * 0.04})`,
          }}
        >
          {clicked ? onText : offText}
        </div>
      </div>

      {/* 点击脉冲 */}
      {clicked && (
        <div
          style={{
            position: "absolute",
            top: 880,
            left: 500,
            width: 90,
            height: 90,
            borderRadius: "50%",
            border: `3px solid ${ACCENT}`,
            opacity: interpolate(pulse, [0, 1], [0.7, 0]),
            transform: `scale(${0.5 + pulse * 1.4})`,
            pointerEvents: "none",
          }}
        />
      )}

      {/* 光标箭头 */}
      {frame >= moveStart && (
        <div
          style={{
            position: "absolute",
            left: cursorX,
            top: cursorY,
            transform: `translateY(${clicked ? 4 : 0}px)`,
            filter: "drop-shadow(0 4px 10px rgba(0,0,0,0.5))",
          }}
        >
          <svg width="54" height="54" viewBox="0 0 24 24" fill="none">
            <path
              d="M5 3l14 7-6 2-3 6z"
              fill="#fff"
              stroke="#12161C"
              strokeWidth="1.4"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      )}
    </AbsoluteFill>
  );
};
