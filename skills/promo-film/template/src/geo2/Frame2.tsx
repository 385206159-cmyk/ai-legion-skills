import React from 'react';
import { AbsoluteFill } from 'remotion';

export const C = {
  paper: '#F6F1E6',
  paperHi: '#FBF7EE',
  ink: '#16130F',
  accent: '#A35C00',
  muted: '#6B665D',
  line: '#D8CFBC',
  seal: '#9E2B1E',
};

export const SERIF = '"SimSun", "宋体", "Songti SC", serif';
export const MONO = '"Consolas", "Courier New", monospace';

export const Frame2: React.FC<{
  children: React.ReactNode;
  page: number;
  pages: number;
  total: number;
  p: number;
  vignette?: boolean;
}> = ({ children, page, pages, total, p, vignette }) => (
  <AbsoluteFill style={{ backgroundColor: C.paper, overflow: 'hidden' }}>
    <AbsoluteFill
      style={{
        backgroundImage: [
          'radial-gradient(1200px 900px at 50% 8%, rgba(255,252,244,0.95), rgba(255,252,244,0) 62%)',
          'radial-gradient(900px 700px at 12% 96%, rgba(163,92,0,0.06), rgba(163,92,0,0) 60%)',
          'repeating-linear-gradient(0deg, rgba(22,19,15,0.028) 0 1px, rgba(0,0,0,0) 1px 6px)',
        ].join(','),
      }}
    />
    <AbsoluteFill style={{ opacity: 0.45 }}>
      {Array.from({ length: 18 }).map((_, i) => (
        <div key={'v' + i} style={{ position: 'absolute', left: i * 60, top: 0, width: 1, height: 1920, background: 'rgba(22,19,15,0.045)' }} />
      ))}
    </AbsoluteFill>

    <div style={{ position: 'absolute', left: 64, top: 74, display: 'flex', alignItems: 'center', gap: 14 }}>
      <div style={{ width: 10, height: 10, borderRadius: 5, background: C.accent }} />
      <div style={{ fontFamily: MONO, fontSize: 25, letterSpacing: '0.18em', color: C.muted }}>GEO VISIBILITY</div>
    </div>
    <div style={{ position: 'absolute', right: 64, top: 70, fontFamily: MONO, fontSize: 28, letterSpacing: '0.1em', color: C.ink, opacity: 0.55 }}>
      {String(page + 1).padStart(2, '0')}/{String(pages).padStart(2, '0')}
    </div>
    <div style={{ position: 'absolute', left: 64, top: 120, width: 952, height: 2, background: 'rgba(22,19,15,0.10)' }}>
      <div style={{ width: 952 * p, height: 2, background: C.accent }} />
    </div>

    {[
      { l: 40, t: 40, rot: 0 },
      { r: 40, t: 40, rot: 90 },
      { l: 40, b: 40, rot: 270 },
      { r: 40, b: 40, rot: 180 },
    ].map((m, i) => (
      <div
        key={'cm' + i}
        style={{
          position: 'absolute',
          left: m.l, right: m.r, top: m.t, bottom: m.b,
          width: 24, height: 24,
          borderTop: '1px solid rgba(22,19,15,0.22)',
          borderLeft: '1px solid rgba(22,19,15,0.22)',
          transform: `rotate(${m.rot}deg)`,
        }}
      />
    ))}

    {children}

    {vignette ? null : (
      <div style={{ position: 'absolute', left: 64, right: 64, bottom: 178, display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 16, letterSpacing: '0.18em', color: 'rgba(22,19,15,0.20)' }}>
        <span>GRID 60 · MARGIN 64</span>
        <span>1080 × 1920 · 30FPS</span>
      </div>
    )}

    <div style={{ position: 'absolute', left: 64, right: 64, bottom: 76, borderTop: '1px solid ' + C.line, paddingTop: 22, display: 'flex', justifyContent: 'space-between' }}>
      <span style={{ fontFamily: MONO, fontSize: 23, letterSpacing: '0.16em', color: C.muted }}>{`GEO 可见性自测 · ${Math.round(total / 30)} 秒 · ${pages} 页`}</span>
      <span style={{ fontFamily: MONO, fontSize: 23, letterSpacing: '0.12em', color: C.muted }}>2026</span>
    </div>
  </AbsoluteFill>
);
