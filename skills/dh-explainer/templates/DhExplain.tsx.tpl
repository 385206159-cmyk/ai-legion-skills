import React from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

/**
 * 数字人讲解版模板（dh-explainer 生成，勿手改 SEGS —— 由 timeline.json 自动写入）
 * 结构：0 → __INTRO_END__ 帧 数字人全屏讲解；之后缩成左下圆形 PIP 常驻；底层主片原样播放。
 * 画布 __FPS__fps / __DURATION__ 帧。
 */
export const V2_FPS = __FPS__;
export const V2_DURATION = __DURATION__;
export const V2_W = 1920;
export const V2_H = 1080;
const INTRO_END = __INTRO_END__;
const PIP_D = __PIP_D__;

const INK = '#07080B';
const PAPER = '#F2F5F8';
const MUTE = '#8A93A3';
const CYAN = '#35D0E0';
const GOLD = '#C9A45C';

const SERIF = 'YXSerif';
const SANS = 'YXSans';

const Fonts: React.FC = () => (
  <style>{`
    @font-face{font-family:'${SERIF}';src:url('${staticFile('library/fonts/noto-serif-sc-vf.ttf')}') format('truetype');font-weight:100 900;}
    @font-face{font-family:'${SANS}';src:url('${staticFile('library/fonts/smiley-sans-oblique.ttf')}') format('truetype');}
  `}</style>
);

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const lerp = (f: number, a: number, b: number, from = 0, to = 1) => interpolate(f, [a, b], [from, to], clamp);

/** 口播分镜（由 audio/vo/timeline.json 生成，帧号对齐配音） */
type Seg = {i: number; text: string; key: string; from: number; to: number; full: boolean};
const SEGS: Seg[] = [
__SEGS__
];

const clipSrc = (i: number) => staticFile(`dh/clip_${String(i).padStart(2, '0')}.mp4`);

/** 数字人原片：只取画面（H3 音轨整体丢弃，声音全部来自配音轨） */
const Dh: React.FC<{i: number; style?: React.CSSProperties}> = ({i, style}) => (
  <OffthreadVideo src={clipSrc(i)} muted style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);

const ClipAt: React.FC<{f: number; render: (i: number) => React.ReactNode}> = ({f, render}) => {
  const s = SEGS.find((x) => f >= x.from && f < x.to) ?? SEGS[SEGS.length - 1];
  return <>{render(s.i)}</>;
};

/* ───────────── 开场：数字人全屏讲解 ───────────── */
const Intro: React.FC<{f: number}> = ({f}) => {
  const {fps} = useVideoConfig();
  const enter = spring({frame: f, fps, config: {damping: 200, mass: 0.9}, durationInFrames: 24});
  // 硬切到 PIP；不做淡出（淡出会露出底层主片自己的旧字幕文字）
  if (f >= INTRO_END) return null;
  return (
    <AbsoluteFill style={{backgroundColor: INK, opacity: 1}}>
      {/* 背景：同一段画面放大高斯虚化，避免 16:9 里两侧出现生硬黑边 */}
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <div style={{position: 'absolute', inset: -60, filter: 'blur(46px) brightness(0.30) saturate(0.85)', transform: 'scale(1.12)'}}>
          <ClipAt f={f} render={(i) => <Dh i={i} />} />
        </div>
      </AbsoluteFill>

      {/* 全幅左暗渐变（贯穿全宽，避免竖直硬边） */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,11,0.97) 0%, rgba(7,8,11,0.93) 34%, rgba(7,8,11,0.55) 56%, rgba(7,8,11,0.06) 78%, rgba(7,8,11,0) 100%)',
        }}
      />

      {/* 人物：1080 方图贴右，左缘再压一层渐变融进文字区 */}
      <div
        style={{
          position: 'absolute',
          left: 742,
          top: 0,
          width: 1080,
          height: 1080,
          transform: `scale(${1.02 - 0.02 * enter})`,
          transformOrigin: 'center',
        }}
      >
        <ClipAt f={f} render={(i) => <Dh i={i} />} />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(90deg, rgba(7,8,11,0.92) 0%, rgba(7,8,11,0.45) 7%, rgba(7,8,11,0) 18%)',
          }}
        />
      </div>

      {/* 左侧主张 */}
      <div style={{position: 'absolute', left: 118, top: 236, width: 640}}>
        <div
          style={{
            fontFamily: SANS,
            fontSize: 25,
            letterSpacing: '0.22em',
            color: CYAN,
            opacity: lerp(f, 0, 14),
            transform: `translateY(${lerp(f, 0, 14, 18, 0)}px)`,
          }}
        >
          __KICKER__
        </div>
        <div style={{height: 2, width: `${lerp(f, 6, 34) * 72}px`, background: GOLD, margin: '26px 0 34px'}} />
        {['__TITLE_L1__', '__TITLE_L2__'].map((line, k) => {
          const t = Math.max(0, f - 16 - k * 8);
          return (
            <div
              key={line}
              style={{
                fontFamily: SERIF,
                fontWeight: 700,
                fontSize: 118,
                lineHeight: 1.16,
                color: PAPER,
                letterSpacing: '-0.02em',
                opacity: lerp(t, 0, 12),
                transform: `translateY(${lerp(t, 0, 14, 40, 0)}px)`,
              }}
            >
              {line}
            </div>
          );
        })}
        <div
          style={{
            marginTop: 44,
            fontFamily: SANS,
            fontSize: 29,
            color: MUTE,
            letterSpacing: '0.04em',
            opacity: lerp(f, 44, 58),
          }}
        >
          __SUB__
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── 之后：左下圆形 PIP 常驻 ───────────── */
const PIP: React.FC<{f: number}> = ({f}) => {
  const {fps} = useVideoConfig();
  if (f < INTRO_END) return null;
  const s = spring({frame: f - INTRO_END, fps, config: {damping: 170, mass: 0.6}, durationInFrames: 18});
  const last = SEGS[SEGS.length - 1];
  if (f >= last.to + 6) return null;
  const fade = f >= last.to ? 1 - lerp(f, last.to, last.to + 6) : 1;
  const D = PIP_D;
  const cx = 72;
  const cy = 1080 - 72 - D;
  return (
    <div
      style={{
        position: 'absolute',
        left: cx,
        top: cy,
        width: D,
        height: D,
        borderRadius: '50%',
        overflow: 'hidden',
        transform: `scale(${0.72 + 0.28 * s})`,
        opacity: s * fade,
        boxShadow: '0 18px 46px rgba(0,0,0,0.55)',
        border: '2px solid rgba(201,164,92,0.85)',
        background: INK,
      }}
    >
      {/* 圆内是 1.375×D 的视频窗口，露出的 D 占原帧 73%（头肩刚好落进圆里，不切发顶） */}
      <div style={{position: 'absolute', left: -D * 0.1875, top: -D * 0.039, width: D * 1.375, height: D * 1.375}}>
        <ClipAt f={f} render={(i) => <Dh i={i} />} />
      </div>
    </div>
  );
};

/* ───────────── 底部字幕 ───────────── */
const Subtitles: React.FC<{f: number}> = ({f}) => {
  const s = SEGS.find((x) => f >= x.from && f < x.to);
  if (!s) return null;
  const local = f - s.from;
  const inP = lerp(local, 0, 7);
  const outP = 1 - lerp(local, s.to - s.from - 4, s.to - s.from);
  const op = Math.min(inP, outP);
  const idx = s.text.indexOf(s.key);
  const before = idx >= 0 ? s.text.slice(0, idx) : s.text;
  const after = idx >= 0 ? s.text.slice(idx + s.key.length) : '';
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 42,
        display: 'flex',
        justifyContent: 'center',
        opacity: op,
        transform: `translateY(${lerp(local, 0, 8, 16, 0)}px)`,
      }}
    >
      <div
        style={{
          fontFamily: SERIF,
          fontWeight: 600,
          fontSize: 54,
          letterSpacing: '0.02em',
          color: '#fff',
          textShadow: '0 3px 0 rgba(0,0,0,0.55), 0 0 26px rgba(0,0,0,0.85)',
          maxWidth: 1560,
          textAlign: 'center',
        }}
      >
        {before}
        <span style={{color: CYAN, fontWeight: 700}}>{s.key}</span>
        {after}
      </div>
    </div>
  );
};

const Frame: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: INK}}>
      <Fonts />
      {/* 主片原样播放（音轨在合成阶段单独混入，这里静音） */}
      <OffthreadVideo src={staticFile('__BASE_SRC__')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      <PIP f={f} />
      <Intro f={f} />
      {/* 底部可读性渐变 + 字幕 */}
      <AbsoluteFill
        style={{
          top: 'auto',
          height: 240,
          background: 'linear-gradient(0deg, rgba(4,5,8,0.55) 0%, rgba(4,5,8,0.18) 48%, rgba(4,5,8,0) 100%)',
        }}
      />
      <Subtitles f={f} />
    </AbsoluteFill>
  );
};

export const DhExplain: React.FC = () => <Frame />;

