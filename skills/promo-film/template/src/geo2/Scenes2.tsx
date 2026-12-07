import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing, spring, staticFile, OffthreadVideo, Img, Sequence } from 'remotion';

/**
 * 数字人镜：clip 以 img: 开头时用静帧占位（H3 未出片时）。
 * delay 必须与 Film2 的 LEAD 一致——旁白在第 6 帧起声，视频若从第 0 帧起播，
 * 画面上嘴已经在动而声音还没到，观感就是"嘴型跟语言没对上"（实测偏 6 帧 = 0.2s）。
 */
const ClipLayer: React.FC<{ clip: string; breathe?: boolean; delay?: number }> = ({ clip, breathe, delay = 0 }) => {
  const f = useCurrentFrame();
  if (clip.startsWith('img:')) {
    return <Img src={staticFile(`host/${clip.slice(4)}.png`)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: breathe ? `scale(${1 + 0.008 * Math.sin(f / 40)})` : undefined }} />;
  }
  return (
    <Sequence from={delay} layout="none">
      <OffthreadVideo src={staticFile(`host/${clip}.mp4`)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} muted />
    </Sequence>
  );
};
import { C, SERIF, MONO } from './Frame2';

const EZ = Easing.bezier(0.2, 0.75, 0.3, 1);
const cl = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

const rise = (f: number, delay: number, dur = 12) =>
  interpolate(f, [delay, delay + dur], [0, 1], { ...cl, easing: EZ });

const Block: React.FC<{ t: number; children: React.ReactNode; accent?: boolean; size: number; weight?: number; style?: React.CSSProperties }> = ({
  t, children, accent, size, weight = 700, style,
}) => (
  <span
    style={{
      display: 'inline-block',
      opacity: t,
      transform: `translateY(${(1 - t) * 26}px) scale(${1.14 - 0.14 * t})`,
      filter: `blur(${(1 - t) * 7}px)`,
      color: accent ? C.accent : C.ink,
      fontStyle: accent ? 'italic' : 'normal',
      fontSize: size,
      fontWeight: weight,
      ...style,
    }}
  >
    {children}
  </span>
);

const Rule: React.FC<{ w: number; delay: number; color?: string }> = ({ w, delay, color }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [delay, delay + 18], [0, 1], { ...cl, easing: EZ });
  return <div style={{ width: w, height: 7, background: color || C.accent, transform: `scaleX(${t})`, transformOrigin: 'left', marginTop: 32, borderRadius: 4 }} />;
};

/* ---------------- 1. 数字人钩子 ---------------- */
export const Host: React.FC<{ clip: string; caption: string; tag: string }> = ({ clip, caption, tag }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 4, fps, config: { damping: 200, mass: 0.7 } });
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 72, top: 300, fontFamily: MONO, fontSize: 26, letterSpacing: '0.2em', color: C.accent, opacity: rise(f, 2) }}>{tag}</div>

      <div
        style={{
          position: 'absolute', left: 132, top: 372, width: 816, height: 816,
          border: '1px solid rgba(22,19,15,0.18)', overflow: 'hidden',
          opacity: s, transform: `scale(${0.97 + 0.03 * s})`, background: '#EFEAE0',
        }}
      >
        <ClipLayer clip={clip} breathe delay={6} />
      </div>

      {/* 相框角标 */}
      {[{ l: 116, t: 356 }, { r: 116, t: 356 }, { l: 116, b: 656 }, { r: 116, b: 656 }].map((m, i) => (
        <div key={i} style={{ position: 'absolute', ...m, width: 22, height: 22, borderTop: i < 2 ? '2px solid ' + C.accent : undefined, borderBottom: i >= 2 ? '2px solid ' + C.accent : undefined, borderLeft: i % 2 === 0 ? '2px solid ' + C.accent : undefined, borderRight: i % 2 === 1 ? '2px solid ' + C.accent : undefined, opacity: rise(f, 16) }} />
      ))}

      <div style={{ position: 'absolute', left: 72, right: 72, top: 1236, fontFamily: SERIF, fontSize: 54, fontWeight: 700, lineHeight: 1.42, color: C.ink, opacity: rise(f, 26), textAlign: 'center' }}>
        {caption}
      </div>
      <Rule w={160} delay={44} />
    </AbsoluteFill>
  );
};

/* ---------------- 2. 大字断言 ---------------- */
export const Hook: React.FC<{ lines: string[]; accent: string }> = ({ lines, accent }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ paddingTop: 610, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.2em', color: C.accent, marginBottom: 30, opacity: rise(f, 2) }}>02 — 判断</div>
      <div style={{ fontFamily: SERIF, fontSize: 92, fontWeight: 700, lineHeight: 1.24 }}>
        <Block t={rise(f, 4)} size={92}>{lines[0]}</Block>
      </div>
      <div style={{ height: 16 }} />
      <div style={{ fontFamily: SERIF, fontSize: 92, fontWeight: 700, lineHeight: 1.24 }}>
        {(() => {
          const i = lines[1].indexOf(accent);
          if (i < 0) return <Block t={rise(f, 14)} size={92}>{lines[1]}</Block>;
          return (
            <>
              <Block t={rise(f, 14)} size={92}>{lines[1].slice(0, i)}</Block>
              <Block t={rise(f, 18)} size={92} accent>{accent}</Block>
              <Block t={rise(f, 22)} size={92}>{lines[1].slice(i + accent.length)}</Block>
            </>
          );
        })()}
      </div>
      <Rule w={240} delay={34} />
    </AbsoluteFill>
  );
};

/* ---------------- 3. 机制图：搜索 → AI → 三个槽位 ---------------- */
export const Mech: React.FC<{ title: string }> = ({ title }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();

  const boxIn = spring({ frame: f - 12, fps, config: { damping: 18, mass: 0.6 } });
  const typed = Math.max(0, Math.min(9, Math.floor((f - 24) / 2.2)));
  const QUERY = '杭州 建站公司哪家好';
  const arrowT = interpolate(f, [48, 66], [0, 1], { ...cl, easing: EZ });
  const aiIn = spring({ frame: f - 62, fps, config: { damping: 12, mass: 0.55 } });
  const pulse = 1 + 0.06 * Math.sin((f - 70) / 7);
  const fork = (i: number) => interpolate(f, [84 + i * 8, 104 + i * 8], [0, 1], { ...cl, easing: EZ });
  const slot = (i: number) => spring({ frame: f - 112 - i * 9, fps, config: { damping: 14, mass: 0.6 } });

  const SLOTS = [
    { name: '云启网络', filled: true },
    { name: '杭城数科', filled: true },
    { name: '？', filled: false },
  ];
  const SY = [540, 684, 828];
  const SX = 800;
  const SW = 224;
  const SH = 96;
  const AIX = 660;
  const AIY = 688;

  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 72, top: 380, fontFamily: SERIF, fontSize: 74, fontWeight: 700, color: C.ink, opacity: rise(f, 2) }}>{title}</div>
      <div style={{ position: 'absolute', left: 72, top: 480, width: 200 * rise(f, 10), height: 7, background: C.accent, borderRadius: 4 }} />

      {/* 搜索框 */}
      <div
        style={{
          position: 'absolute', left: 64, top: 640, width: 424, height: 96,
          border: '2px solid ' + C.ink, borderRadius: 48, background: C.paperHi,
          display: 'flex', alignItems: 'center', paddingLeft: 34, paddingRight: 24,
          opacity: Math.min(1, boxIn * 1.3), transform: `translateX(${(1 - boxIn) * -40}px)`,
          boxShadow: '0 6px 0 rgba(22,19,15,0.07)',
        }}
      >
        <svg width="30" height="30" viewBox="0 0 24 24" style={{ marginRight: 18, opacity: 0.65 }}>
          <circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke={C.ink} strokeWidth="2.2" />
          <line x1="15.5" y1="15.5" x2="21" y2="21" stroke={C.ink} strokeWidth="2.6" strokeLinecap="round" />
        </svg>
        <div style={{ fontFamily: SERIF, fontSize: 30, color: C.ink, whiteSpace: 'nowrap' }}>
          {QUERY.slice(0, typed)}
          <span style={{ opacity: f % 20 < 10 ? 1 : 0, color: C.accent }}>|</span>
        </div>
      </div>

      {/* 箭头 */}
      <svg width="1080" height="1920" style={{ position: 'absolute', left: 0, top: 0 }}>
        <line x1={496} y1={AIY} x2={496 + (AIX - 66 - 496) * arrowT} y2={AIY} stroke={C.ink} strokeWidth="3" opacity={0.55} />
        <path d={`M ${AIX - 74} ${AIY - 9} L ${AIX - 60} ${AIY} L ${AIX - 74} ${AIY + 9}`} fill="none" stroke={C.ink} strokeWidth="3" opacity={0.55 * arrowT} strokeLinecap="round" strokeLinejoin="round" />

        {/* AI 节点外环 */}
        <circle cx={AIX} cy={AIY} r={70 * pulse} fill="none" stroke={C.accent} strokeWidth="1.5" opacity={0.28 * aiIn} />
        <circle cx={AIX} cy={AIY} r={60} fill={C.ink} opacity={aiIn} transform={`translate(${AIX} ${AIY}) scale(${0.6 + 0.4 * aiIn}) translate(${-AIX} ${-AIY})`} />
        <text x={AIX} y={AIY + 15} textAnchor="middle" fontFamily={MONO} fontSize="40" fill={C.paperHi} opacity={aiIn}>AI</text>

        {/* 三条分叉 */}
        {SLOTS.map((_, i) => {
          const t = fork(i);
          const y2 = SY[i] + SH / 2;
          const x1 = AIX + 60;
          const xm = AIX + 110;
          return (
            <path
              key={i}
              d={`M ${x1} ${AIY} C ${xm} ${AIY}, ${xm} ${y2}, ${SX - 8} ${y2}`}
              fill="none" stroke={i === 2 ? C.accent : C.ink} strokeWidth={i === 2 ? 3.4 : 2.6}
              opacity={(i === 2 ? 0.9 : 0.45) * t}
              strokeDasharray="600" strokeDashoffset={600 * (1 - t)} strokeLinecap="round"
            />
          );
        })}
      </svg>

      {/* 三个槽位 */}
      {SLOTS.map((s, i) => {
        const k = slot(i);
        const empty = !s.filled;
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: SX, top: SY[i], width: SW, height: SH,
              border: empty ? `3px dashed ${C.accent}` : '2px solid ' + C.ink,
              borderRadius: 12,
              background: empty ? 'rgba(163,92,0,0.07)' : C.paperHi,
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              opacity: Math.min(1, k * 1.4),
              transform: `translateX(${(1 - k) * 50}px) scale(${0.86 + 0.14 * k})`,
            }}
          >
            <span style={{ fontFamily: SERIF, fontSize: empty ? 46 : 36, fontWeight: 700, color: empty ? C.accent : C.ink, letterSpacing: '0.04em' }}>
              {s.name}
            </span>
            {empty ? (
              <div style={{ position: 'absolute', left: 0, top: SH + 14, width: SW, textAlign: 'center', fontFamily: SERIF, fontSize: 26, color: C.accent, opacity: f > 168 ? 1 : 0 }}>
                ← 你在这里
              </div>
            ) : null}
          </div>
        );
      })}

      <div style={{ position: 'absolute', left: 72, top: 1054, borderLeft: '6px solid ' + C.accent, paddingLeft: 30, opacity: rise(f, 150) }}>
        <div style={{ fontFamily: SERIF, fontSize: 44, color: C.ink, lineHeight: 1.55 }}>一次回答，只给三个位置。</div>
        <div style={{ fontFamily: SERIF, fontSize: 44, color: C.accent, lineHeight: 1.55, fontWeight: 700 }}>第三个位置，永远抢得最凶。</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- 4. 数据锚点 ---------------- */
export const BigNum: React.FC<{ title: string; target: number; unit: string; note: string }> = ({ title, target, unit, note }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const roll = interpolate(f, [16, 96], [0, target], { ...cl, easing: Easing.out(Easing.cubic) });
  const shown = (roll / 10).toFixed(1);
  const [intPart, decPart] = shown.split('.');

  const bars = 54;
  const barT = (i: number) => interpolate(f, [50 + i * 1.4, 66 + i * 1.4], [0, 1], cl);
  const seat = (i: number) => spring({ frame: f - 118 - i * 10, fps, config: { damping: 13, mass: 0.6 } });

  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 72, top: 286, fontFamily: SERIF, fontSize: 46, color: C.muted, opacity: rise(f, 2) }}>{title}</div>

      <div style={{ position: 'absolute', left: 66, top: 356, display: 'flex', alignItems: 'flex-end', gap: 10 }}>
        <div style={{ fontFamily: MONO, fontSize: 148, fontWeight: 700, color: C.ink, lineHeight: 1, letterSpacing: '-0.03em' }}>
          {intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
          <span style={{ fontSize: 92 }}>.{decPart}</span>
        </div>
        <div style={{ fontFamily: SERIF, fontSize: 44, color: C.accent, paddingBottom: 20, fontWeight: 700 }}>万</div>
      </div>
      <div style={{ position: 'absolute', left: 72, top: 522, fontFamily: SERIF, fontSize: 34, color: C.muted, opacity: rise(f, 100) }}>{unit}</div>

      {/* 轴标 */}
      <div style={{ position: 'absolute', left: 72, top: 604, fontFamily: SERIF, fontSize: 25, color: C.muted, opacity: rise(f, 44) }}>全国登记在册</div>
      <div style={{ position: 'absolute', left: 800, width: 224, top: 604, textAlign: 'center', fontFamily: SERIF, fontSize: 25, color: C.accent, opacity: rise(f, 112) }}>AI 一次念的</div>

      {/* 密集竖线阵 = 海量企业 */}
      <div style={{ position: 'absolute', left: 72, top: 646, width: 640, height: 300, display: 'flex', alignItems: 'flex-end', gap: 7 }}>
        {Array.from({ length: bars }).map((_, i) => {
          const h = 90 + ((i * 37) % 170);
          return <div key={i} style={{ width: 5, height: h * barT(i), background: C.ink, opacity: 0.22, borderRadius: 3 }} />;
        })}
      </div>

      {/* 3 个席位 */}
      <div style={{ position: 'absolute', left: 800, top: 646, display: 'flex', flexDirection: 'column', gap: 26 }}>
        {[1, 2, 3].map((n, i) => {
          const k = seat(i);
          return (
            <div key={n} style={{
              width: 210, height: 82, border: `2px solid ${C.accent}`, borderRadius: 12,
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14,
              background: 'rgba(163,92,0,0.06)',
              opacity: Math.min(1, k * 1.4), transform: `translateX(${(1 - k) * 44}px)`,
            }}>
              <span style={{ fontFamily: SERIF, fontSize: 46, fontWeight: 700, color: C.accent }}>{n}</span>
              <span style={{ fontFamily: SERIF, fontSize: 28, color: C.accent, opacity: 0.8 }}>号位</span>
            </div>
          );
        })}
      </div>

      <div style={{ position: 'absolute', left: 72, right: 72, top: 1050, fontFamily: SERIF, fontSize: 40, lineHeight: 1.65, color: C.ink, opacity: rise(f, 156) }}>
        六千多万家在争，<span style={{ color: C.accent, fontStyle: 'italic' }}>它一次只念三个</span>。
      </div>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 1160, fontFamily: SERIF, fontSize: 25, color: C.muted, opacity: rise(f, 176) }}>{note}</div>
    </AbsoluteFill>
  );
};

/* ---------------- 5. 步骤 ---------------- */
export const Step: React.FC<{ no: string; title: string; note: string; icon: 'list' | 'ask' }> = ({ no, title, note, icon }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const big = spring({ frame: f - 2, fps, config: { damping: 200, mass: 0.7 } });
  return (
    <AbsoluteFill style={{ paddingTop: 540, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: 36 }}>
        <div style={{ fontFamily: SERIF, fontSize: 200, fontWeight: 700, color: C.accent, opacity: 0.15, lineHeight: 1, transform: `translateX(${(1 - big) * -40}px)` }}>{no}</div>
        <div style={{ width: 150, height: 150, border: '3px solid ' + C.ink, borderRadius: 16, display: 'flex', alignItems: 'center', justifyContent: 'center', marginTop: 26, opacity: rise(f, 6) }}>
          {icon === 'list' ? (
            <svg width="80" height="80" viewBox="0 0 40 40">
              {[9, 20, 31].map((y, i) => (
                <g key={i}>
                  <circle cx="8" cy={y} r="2.6" fill={C.accent} />
                  <line x1="15" y1={y} x2="34" y2={y} stroke={C.ink} strokeWidth="2.6" strokeLinecap="round" opacity={0.7} />
                </g>
              ))}
            </svg>
          ) : (
            <svg width="80" height="80" viewBox="0 0 40 40">
              <rect x="5" y="8" width="30" height="20" rx="5" fill="none" stroke={C.ink} strokeWidth="2.6" opacity={0.7} />
              <path d="M13 28 L13 34 L20 28" fill={C.ink} opacity={0.7} />
              <circle cx="14" cy="18" r="1.9" fill={C.accent} />
              <circle cx="20" cy="18" r="1.9" fill={C.accent} />
              <circle cx="26" cy="18" r="1.9" fill={C.accent} />
            </svg>
          )}
        </div>
      </div>
      <div style={{ marginTop: 34, fontFamily: SERIF, fontSize: 92, fontWeight: 700, color: C.ink, opacity: rise(f, 10) }}>{title}</div>
      <Rule w={200} delay={24} />
      <div style={{ marginTop: 38, fontFamily: SERIF, fontSize: 40, lineHeight: 1.7, color: C.muted, maxWidth: 880, opacity: rise(f, 30, 16) }}>{note}</div>
    </AbsoluteFill>
  );
};

/* ---------------- 6. 刻度 ---------------- */
export const Scale: React.FC<{ title: string; labels: string[]; cur: number }> = ({ title, labels, cur }) => {
  const f = useCurrentFrame();
  const knob = spring({ frame: f - 30, fps: 30, config: { damping: 16, mass: 0.85 } });
  const x = (i: number) => 118 + i * 330;
  const pos = x(0) + (x(cur) - x(0)) * knob;
  return (
    <AbsoluteFill style={{ paddingTop: 560, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 64, fontWeight: 700, color: C.ink, lineHeight: 1.34, opacity: rise(f, 2), maxWidth: 880 }}>{title}</div>
      <div style={{ position: 'relative', marginTop: 140, height: 300 }}>
        <div style={{ position: 'absolute', left: 118, right: 60, top: 40, height: 3, background: C.line }} />
        <div style={{ position: 'absolute', left: 118, top: 40, height: 3, background: C.accent, width: Math.max(0, pos - 118) }} />
        {labels.map((lb, i) => {
          const on = i <= cur;
          const active = i === cur;
          return (
            <div key={i} style={{ position: 'absolute', left: x(i) - 108, top: 0, width: 216, textAlign: 'center' }}>
              <div style={{ width: active ? 54 : 28, height: active ? 54 : 28, borderRadius: 30, margin: '13px auto 0', background: active ? C.accent : on ? '#D9A85E' : C.line }} />
              <div style={{ marginTop: 34, fontFamily: SERIF, fontSize: 34, whiteSpace: 'nowrap', fontWeight: active ? 700 : 400, color: active ? C.accent : C.muted }}>{lb}</div>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 40, fontFamily: SERIF, fontSize: 36, color: C.muted, lineHeight: 1.7, opacity: rise(f, 52) }}>出现次数越少，你离客户越远。</div>
    </AbsoluteFill>
  );
};

/* ---------------- 7. 三个原因 ---------------- */
export const Reasons: React.FC<{ title: string; items: { no: string; text: string; note: string }[] }> = ({ title, items }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ paddingTop: 520, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 68, fontWeight: 700, color: C.ink, opacity: rise(f, 2) }}>{title}</div>
      <div style={{ marginTop: 80 }}>
        {items.map((it, i) => {
          const t = rise(f, 14 + i * 12, 14);
          return (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 28, paddingBottom: 34, marginBottom: 30, borderBottom: `1px solid ${C.line}`, opacity: t, transform: `translateY(${(1 - t) * 26}px)` }}>
              <div style={{ fontFamily: MONO, fontSize: 26, color: C.accent, opacity: 0.75, width: 44 }}>{it.no}</div>
              <div style={{ fontFamily: SERIF, fontSize: 82, fontWeight: 700, color: C.ink, width: 300 }}>{it.text}</div>
              <div style={{ fontFamily: SERIF, fontSize: 36, color: C.muted, flex: 1 }}>{it.note}</div>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 26, fontFamily: SERIF, fontSize: 38, color: C.ink, lineHeight: 1.6, opacity: rise(f, 132) }}>
        改，也按这个顺序：先能抓，再一致，后铺量。
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- 8. 数字人承接 ---------------- */
export const HostOut: React.FC<{ clip: string; caption: string; cmd: string; note: string }> = ({ clip, caption, cmd, note }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 4, fps, config: { damping: 200, mass: 0.7 } });
  const hit = spring({ frame: f - 66, fps, config: { damping: 12, mass: 0.5 } });
  const seal = spring({ frame: f - 82, fps, config: { damping: 9, mass: 0.6 } });
  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute', left: 232, top: 300, width: 616, height: 616, overflow: 'hidden',
        border: '1px solid rgba(22,19,15,0.18)', background: '#EFEAE0',
        opacity: s, transform: `scale(${0.97 + 0.03 * s})`,
      }}>
        <ClipLayer clip={clip} delay={6} />
      </div>

      <div style={{ position: 'absolute', left: 72, right: 72, top: 1000, fontFamily: SERIF, fontSize: 46, fontWeight: 700, lineHeight: 1.45, color: C.ink, textAlign: 'center', opacity: rise(f, 20) }}>
        {caption}
      </div>

      <div style={{ position: 'absolute', left: 0, right: 0, top: 1110, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 44, opacity: rise(f, 34) }}>
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: 14, border: '3px solid ' + C.accent, borderRadius: 20,
          padding: '22px 34px', background: 'rgba(163,92,0,0.06)',
          transform: `scale(${0.86 + 0.14 * hit})`, opacity: Math.min(1, hit * 1.4),
        }}>
          <span style={{ fontFamily: SERIF, fontSize: 40, color: C.ink }}>评论区打</span>
          <span style={{ fontFamily: SERIF, fontSize: 50, fontWeight: 700, color: C.accent }}>「{cmd}」</span>
        </div>
        <div style={{
          width: 132, height: 132, border: '6px solid ' + C.seal, borderRadius: 10,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          color: C.seal, fontFamily: SERIF, fontSize: 42, fontWeight: 700, lineHeight: 1.1, textAlign: 'center',
          transform: `rotate(-9deg) scale(${1.5 - 0.5 * seal})`, opacity: Math.min(1, seal * 1.6),
        }}>
          <div>已<br />自测</div>
        </div>
      </div>

      <div style={{ position: 'absolute', left: 72, right: 72, top: 1330, fontFamily: SERIF, fontSize: 34, color: C.muted, textAlign: 'center', opacity: rise(f, 96) }}>{note}</div>
    </AbsoluteFill>
  );
};
