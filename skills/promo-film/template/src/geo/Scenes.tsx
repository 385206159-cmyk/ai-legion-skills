import React from 'react';
import { AbsoluteFill, useCurrentFrame, interpolate, Easing, spring, useVideoConfig } from 'remotion';
import { C, SERIF, MONO } from './GeoFrame';

const EZ = Easing.bezier(0.2, 0.75, 0.3, 1);

const rise = (f: number, delay: number, dur = 12) =>
  interpolate(f, [delay, delay + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EZ });

/** 逐块压印：opacity + scale + blur */
const Block: React.FC<{ t: number; children: React.ReactNode; accent?: boolean; size: number; style?: React.CSSProperties }> = ({
  t, children, accent, size, style,
}) => (
  <span
    style={{
      display: 'inline-block',
      opacity: t,
      transform: `translateY(${(1 - t) * 26}px) scale(${1.16 - 0.16 * t})`,
      filter: `blur(${(1 - t) * 8}px)`,
      color: accent ? C.accent : C.ink,
      fontStyle: accent ? 'italic' : 'normal',
      fontSize: size,
      ...style,
    }}
  >
    {children}
  </span>
);

/** 一行文字，支持行内强调词 */
const Line: React.FC<{ text: string; accent?: string; delay: number; size: number; align?: 'left' | 'center' }> = ({
  text, accent, delay, size, align = 'left',
}) => {
  const f = useCurrentFrame();
  const parts = accent && text.includes(accent) ? text.split(accent) : null;
  const gaps = size * 0.06;
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: gaps, lineHeight: 1.14 }}>
      {parts ? (
        <>
          {parts[0] ? <Block t={rise(f, delay)} size={size} style={{ fontWeight: 700 }}>{parts[0]}</Block> : null}
          <Block t={rise(f, delay + 3)} size={size} accent style={{ fontWeight: 700 }}>{accent}</Block>
          {parts[1] ? <Block t={rise(f, delay + 6)} size={size} style={{ fontWeight: 700 }}>{parts[1]}</Block> : null}
        </>
      ) : (
        <Block t={rise(f, delay)} size={size} style={{ fontWeight: 700 }}>{text}</Block>
      )}
    </div>
  );
};

const Rule: React.FC<{ w: number; delay: number }> = ({ w, delay }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [delay, delay + 18], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EZ });
  return <div style={{ width: w, height: 7, background: C.accent, transform: `scaleX(${t})`, transformOrigin: 'left', marginTop: 34, borderRadius: 4 }} />;
};

export const Open: React.FC<{ brand: string; sub: string }> = ({ brand, sub }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 6, fps, config: { damping: 200, mass: 0.6 } });
  const line = interpolate(f, [4, 30], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ width: 320 * line, height: 2, background: C.ink, opacity: 0.25, marginBottom: 48 }} />
      <div style={{ fontFamily: SERIF, fontSize: 108, fontWeight: 700, color: C.ink, lineHeight: 1.16, opacity: s, transform: `translateY(${(1 - s) * 30}px)`, letterSpacing: '0.02em' }}>
        {brand}
      </div>
      <div style={{ marginTop: 40, fontFamily: MONO, fontSize: 30, letterSpacing: '0.22em', color: C.accent, opacity: rise(f, 26) }}>
        {sub}
      </div>
      <div style={{ marginTop: 90, fontFamily: SERIF, fontSize: 38, lineHeight: 1.7, color: C.muted, opacity: rise(f, 38), maxWidth: 820 }}>
        客户换了个地方找供应商。<br />你在不在那份名单里，得测一次才知道。
      </div>
    </AbsoluteFill>
  );
};

export const Assert: React.FC<{ lines: string[]; accent: string }> = ({ lines, accent }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ paddingTop: 610, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.2em', color: C.accent, marginBottom: 30, opacity: rise(f, 2) }}>
        {String(1).padStart(2, '0')} — 判断
      </div>
      <Line text={lines[0]} delay={4} size={92} />
      <div style={{ height: 18 }} />
      <Line text={lines[1]} accent={accent} delay={14} size={92} />
      <Rule w={240} delay={30} />
    </AbsoluteFill>
  );
};

export const Step: React.FC<{ no: string; title: string; note: string }> = ({ no, title, note }) => {
  const f = useCurrentFrame();
  const big = rise(f, 0, 16);
  return (
    <AbsoluteFill style={{ paddingTop: 570, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 210, fontWeight: 700, color: C.accent, opacity: 0.16 * big, lineHeight: 1, transform: `translateX(${(1 - big) * -40}px)` }}>
        {no}
      </div>
      <div style={{ marginTop: 22 }}>
        <Line text={title} delay={8} size={96} />
      </div>
      <Rule w={200} delay={24} />
      <div style={{ marginTop: 40, fontFamily: SERIF, fontSize: 40, lineHeight: 1.7, color: C.muted, maxWidth: 860, opacity: rise(f, 30, 16) }}>
        {note}
      </div>
    </AbsoluteFill>
  );
};

export const Scale: React.FC<{ title: string; labels: string[]; cur: number }> = ({ title, labels, cur }) => {
  const f = useCurrentFrame();
  const knob = spring({ frame: f - 24, fps: 30, config: { damping: 16, mass: 0.8 } });
  const x = (i: number) => 118 + i * 330;
  const p = knob;
  const pos = x(0) + (x(cur) - x(0)) * p;
  return (
    <AbsoluteFill style={{ paddingTop: 570, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 62, fontWeight: 700, color: C.ink, lineHeight: 1.35, opacity: rise(f, 2), maxWidth: 880 }}>
        {title}
      </div>
      <div style={{ position: 'relative', marginTop: 150, height: 300 }}>
        <div style={{ position: 'absolute', left: 118, right: 60, top: 40, height: 3, background: C.line }} />
        <div style={{ position: 'absolute', left: 118, top: 40, height: 3, background: C.accent, width: Math.max(0, pos - 118) }} />
        {labels.map((lb, i) => {
          const on = i <= cur;
          const active = i === cur;
          return (
            <div key={i} style={{ position: 'absolute', left: x(i) - 108, top: 0, width: 216, textAlign: 'center' }}>
              <div
                style={{
                  width: active ? 52 : 28, height: active ? 52 : 28, borderRadius: 30, margin: '16px auto 0',
                  background: active ? C.accent : on ? '#D9A85E' : C.line,
                }}
              />
              <div style={{ marginTop: 34, fontFamily: SERIF, fontSize: 34, whiteSpace: 'nowrap', fontWeight: active ? 700 : 400, color: active ? C.accent : C.muted }}>
                {lb}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 40, fontFamily: SERIF, fontSize: 36, color: C.muted, lineHeight: 1.7, opacity: rise(f, 46) }}>
        出现次数越少，你离客户越远。
      </div>
    </AbsoluteFill>
  );
};

export const Cols: React.FC<{ title: string; cols: { no: string; text: string; note: string }[] }> = ({ title, cols }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ paddingTop: 530, paddingLeft: 62, paddingRight: 62 }}>
      <div style={{ fontFamily: SERIF, fontSize: 66, fontWeight: 700, color: C.ink, opacity: rise(f, 2) }}>{title}</div>
      <div style={{ display: 'flex', gap: 20, marginTop: 70 }}>
        {cols.map((c, i) => {
          const t = rise(f, 12 + i * 8, 14);
          return (
            <div
              key={i}
              style={{
                flex: 1, border: '1px solid ' + C.line, background: 'rgba(255,253,247,0.72)', borderRadius: 18,
                padding: '26px 20px 32px', opacity: t, transform: `translateY(${(1 - t) * 40}px)`,
              }}
            >
              <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: '0.14em', color: C.accent }}>{c.no}</div>
              <div style={{ marginTop: 20, fontFamily: SERIF, fontSize: 56, fontWeight: 700, color: C.ink, lineHeight: 1.2 }}>
                {c.text.split('').map((ch, k) => <div key={k}>{ch}</div>)}
              </div>
              <div style={{ marginTop: 24, fontFamily: SERIF, fontSize: 23, lineHeight: 1.6, color: C.muted }}>{c.note}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Flow: React.FC<{ title: string; steps: string[] }> = ({ title, steps }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ paddingTop: 570, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 66, fontWeight: 700, color: C.ink, opacity: rise(f, 2) }}>{title}</div>
      <div style={{ marginTop: 100 }}>
        {steps.map((s, i) => {
          const t = rise(f, 14 + i * 10, 14);
          return (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 30, marginBottom: 30, opacity: t, transform: `translateX(${(1 - t) * 40}px)` }}>
              <div style={{ width: 54, height: 54, borderRadius: 27, border: '2px solid ' + C.accent, color: C.accent, fontFamily: MONO, fontSize: 26, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {i + 1}
              </div>
              <div style={{ fontFamily: SERIF, fontSize: 82, fontWeight: 700, color: C.ink }}>{s}</div>
              {i < steps.length - 1 ? <div style={{ flex: 1, height: 1, background: C.line, marginLeft: 20 }} /> : null}
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 40, fontFamily: SERIF, fontSize: 34, color: C.muted, opacity: rise(f, 52) }}>顺序不能乱：先能抓，再一致，后铺量。</div>
    </AbsoluteFill>
  );
};

export const Outro: React.FC<{ brand: string; cmd: string; note: string }> = ({ brand, cmd, note }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const hit = spring({ frame: f - 14, fps, config: { damping: 12, mass: 0.5 } });
  const seal = spring({ frame: f - 36, fps, config: { damping: 9, mass: 0.6 } });
  return (
    <AbsoluteFill style={{ paddingTop: 500, paddingLeft: 72, paddingRight: 72 }}>
      <div style={{ fontFamily: SERIF, fontSize: 76, fontWeight: 700, color: C.ink, opacity: rise(f, 2) }}>{brand}</div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 46, marginTop: 76 }}>
        <div
          style={{
            display: 'inline-flex', alignItems: 'center', gap: 18,
            border: '3px solid ' + C.accent, borderRadius: 20, padding: '24px 34px',
            transform: `scale(${0.86 + 0.14 * hit})`, opacity: Math.min(1, hit * 1.4),
            background: 'rgba(163,92,0,0.06)',
          }}
        >
          <span style={{ fontFamily: SERIF, fontSize: 46, color: C.ink }}>{cmd.split('「')[0]}</span>
          <span style={{ fontFamily: SERIF, fontSize: 56, fontWeight: 700, color: C.accent }}>「可见性」</span>
        </div>
        <div
          style={{
            width: 138, height: 138, border: '6px solid #9E2B1E', borderRadius: 10,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: '#9E2B1E', fontFamily: SERIF, fontSize: 44, fontWeight: 700, lineHeight: 1.1,
            transform: `rotate(-9deg) scale(${1.5 - 0.5 * seal})`, opacity: Math.min(1, seal * 1.6),
            textAlign: 'center',
          }}
        >
          <div>已<br />自测</div>
        </div>
      </div>
      <div style={{ marginTop: 54, fontFamily: SERIF, fontSize: 40, lineHeight: 1.7, color: C.muted, opacity: rise(f, 44) }}>
        {note}
      </div>
    </AbsoluteFill>
  );
};
