import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, spring, interpolate } from "remotion";

const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';

type Msg = {
  at: number;
  side: "left" | "right";
  text: string;
  card?: boolean;
};

const MESSAGES: Msg[] = [
  { at: 15, side: "left", text: "做个小程序大概多少钱？" },
  { at: 45, side: "right", text: "基础版 3000 起，7 到 12 个工作日能上线" },
  { at: 78, side: "left", text: "能先看看做过的案例吗" },
  { at: 108, side: "right", text: "发你两个同行业的，都在富阳本地" },
  { at: 136, side: "right", text: "", card: true },
  { at: 178, side: "left", text: "这个能对接我们自己的微信吗" },
  { at: 208, side: "right", text: "可以，走公众号授权，不用另做账号" },
];

const Bubble: React.FC<{ msg: Msg; frame: number; fps: number }> = ({ msg, frame, fps }) => {
  const local = frame - msg.at;
  if (local < 0) return null;
  const enter = spring({ frame: local, fps, config: { damping: 16, mass: 0.6, stiffness: 140 } });
  const opacity = interpolate(enter, [0, 1], [0, 1]);
  const translateY = interpolate(enter, [0, 1], [28, 0]);
  const scale = interpolate(enter, [0, 1], [0.94, 1]);
  const isRight = msg.side === "right";

  return (
    <div
      style={{
        display: "flex",
        justifyContent: isRight ? "flex-end" : "flex-start",
        marginBottom: 26,
        opacity,
        transform: `translateY(${translateY}px) scale(${scale})`,
      }}
    >
      {!isRight && (
        <div
          style={{
            width: 78,
            height: 78,
            borderRadius: 12,
            background: "#1F2733",
            color: "#E8B45C",
            fontSize: 34,
            fontWeight: 700,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            marginRight: 18,
            flexShrink: 0,
          }}
        >
          客
        </div>
      )}
      <div
        style={{
          maxWidth: 720,
          padding: msg.card ? "30px 34px" : "28px 34px",
          borderRadius: 18,
          fontSize: 40,
          lineHeight: 1.45,
          color: "#111",
          background: isRight ? "#95EC69" : "#FFFFFF",
          boxShadow: "0 4px 14px rgba(0,0,0,0.06)",
          position: "relative",
        }}
      >
        {msg.card && (
          <div>
            <div style={{ display: "flex", gap: 26, alignItems: "center" }}>
              <div
                style={{
                  width: 170,
                  height: 124,
                  borderRadius: 10,
                  background: "linear-gradient(135deg,#1F2733,#3B4B60)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "#E8B45C",
                  fontSize: 32,
                  fontWeight: 700,
                }}
              >
                案例
              </div>
              <div>
                <div style={{ fontSize: 40, fontWeight: 700 }}>餐饮 · 美业</div>
                <div style={{ fontSize: 28, color: "rgba(0,0,0,0.45)", marginTop: 8 }}>
                  富阳本地 · 已上线
                </div>
              </div>
            </div>
          </div>
        )}
        {msg.text}
      </div>
      {isRight && (
        <div
          style={{
            width: 78,
            height: 78,
            borderRadius: 12,
            background: "#0E1116",
            color: "#E8B45C",
            fontSize: 30,
            fontWeight: 700,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            marginLeft: 18,
            flexShrink: 0,
          }}
        >
          佑
        </div>
      )}
    </div>
  );
};

export const WeChatService: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const caretOn = Math.floor(frame / 16) % 2 === 0;
  const typing = frame > 150 && frame < 176;

  return (
    <AbsoluteFill style={{ background: "#EDEDED", fontFamily: FONT }}>
      {/* 状态栏 */}
      <div
        style={{
          height: 96,
          background: "#F7F7F7",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 46px",
          fontSize: 30,
          color: "#111",
          fontWeight: 600,
        }}
      >
        <span>14:30</span>
        <span style={{ fontSize: 26, color: "#666", fontWeight: 400 }}>5G · 100%</span>
      </div>

      {/* 导航栏 */}
      <div
        style={{
          height: 118,
          background: "#F7F7F7",
          borderBottom: "1px solid #DCDCDC",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          position: "relative",
        }}
      >
        <div style={{ position: "absolute", left: 44, fontSize: 44, color: "#333" }}>‹</div>
        <div style={{ fontSize: 42, fontWeight: 700, color: "#111" }}>佑心宁容 · 在线咨询</div>
        <div style={{ position: "absolute", right: 44, fontSize: 40, color: "#333" }}>···</div>
      </div>

      {/* 聊天区 */}
      <div style={{ padding: "34px 40px", flex: 1, display: "flex", flexDirection: "column", justifyContent: "flex-end" }}>
        <div style={{ textAlign: "center", fontSize: 26, color: "#9A9A9A", marginBottom: 26 }}>
          今天 14:30
        </div>
        {MESSAGES.map((m, i) => (
          <Bubble key={i} msg={m} frame={frame} fps={fps} />
        ))}
        {typing && (
          <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 6 }}>
            <div style={{ fontSize: 26, color: "#8A8A8A" }}>对方正在输入…</div>
          </div>
        )}
      </div>

      {/* 输入栏 */}
      <div
        style={{
          height: 132,
          background: "#F7F7F7",
          borderTop: "1px solid #DCDCDC",
          display: "flex",
          alignItems: "center",
          gap: 26,
          padding: "0 40px",
        }}
      >
        <div style={{ fontSize: 52, color: "#4A4A4A" }}>◎</div>
        <div
          style={{
            flex: 1,
            height: 78,
            background: "#FFFFFF",
            borderRadius: 14,
            display: "flex",
            alignItems: "center",
            padding: "0 24px",
            fontSize: 34,
            color: "#B0B0B0",
          }}
        >
          <span style={{ width: 3, height: 40, background: "#2AAE67", marginRight: 8, opacity: caretOn ? 1 : 0 }} />
          想说点什么…
        </div>
        <div style={{ fontSize: 46, color: "#4A4A4A" }}>☺</div>
        <div style={{ fontSize: 46, color: "#4A4A4A" }}>＋</div>
      </div>
    </AbsoluteFill>
  );
};
