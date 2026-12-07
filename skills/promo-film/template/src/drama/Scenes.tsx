import React from 'react';
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { SHOTS } from './timeline';
import type { CardData } from './timeline';

export const C = {
  bg: '#0A0B0D',
  bg2: '#12141A',
  ink: '#F3EEE5',
  dim: '#8A8377',
  accent: '#E2703A',
  red: '#C1372B',
  paper: '#FAF6EC',
  line: '#D9CFBB',
};
const HEI = '"Microsoft YaHei","PingFang SC","SimHei",system-ui,sans-serif';

const Tag: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      fontFamily: HEI,
      fontSize: 24,
      letterSpacing: 3,
      color: C.dim,
      display: 'flex',
      alignItems: 'center',
      gap: 14,
    }}
  >
    <span style={{ width: 44, height: 3, background: C.accent, display: 'inline-block' }} />
    {text}
  </div>
);

/* ---------- 人物镜 ---------- */
export const Host: React.FC<{
  clip: string;
  who: string;
  line: string;
  note?: string;
  cta?: boolean;
  ctaText?: string;
  ctaSub?: string;
  idx: number;
  zoom?: number;
  flip?: boolean;
}> = ({ clip, who, line, note, cta, ctaText, ctaSub, idx, zoom = 1, flip = false }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inY = interpolate(f, [0, 26], [10, 0], { extrapolateRight: 'clamp' });
  const lineIn = spring({ frame: f - 1, fps, config: { damping: 26, mass: 0.5 } });
  const ctaIn = spring({ frame: f - 18, fps, config: { damping: 200 } });

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <div style={{ position: 'absolute', top: 0, left: 0, width: 1080, height: 1240, overflow: 'hidden' }}>
        <OffthreadVideo
          src={staticFile(`drama/h3v2/${clip}.mp4`)}
          muted
          style={{
            width: 1080,
            height: 1240,
            objectFit: 'cover',
            transform: `translateY(${inY}px) scale(${zoom}) scaleX(${flip ? -1 : 1})`,
            filter: 'contrast(1.04) saturate(0.95)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 0,
            bottom: 0,
            width: 1080,
            height: 420,
            background: `linear-gradient(180deg, rgba(10,11,13,0) 0%, rgba(10,11,13,0.45) 58%, ${C.bg} 100%)`,
          }}
        />
      </div>

      <div style={{ position: 'absolute', left: 96, top: 1280 }}>
        <Tag text={who} />
      </div>

      <div
        style={{
          position: 'absolute',
          left: 96,
          right: 96,
          top: 1318,
          fontFamily: HEI,
          fontSize: 54,
          lineHeight: 1.42,
          fontWeight: 700,
          color: C.ink,
          letterSpacing: 1,
          opacity: lineIn,
          transform: `translateY(${interpolate(lineIn, [0, 1], [18, 0])}px)`,
        }}
      >
        {line}
      </div>

      {note ? (
        <div
          style={{
            position: 'absolute',
            left: 96,
            right: 150,
            top: 1440,
            fontFamily: HEI,
            fontSize: 26,
            lineHeight: 1.6,
            color: C.dim,
            letterSpacing: 0.5,
            opacity: interpolate(f, [6, 16], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          }}
        >
          {note}
        </div>
      ) : null}

      {/* 十一段进度 */}
      {/* 底距 330：抖音/TikTok 底部 300–484px 被文案与导航覆盖，压到 170 会被吃掉（来源见 legion-git-learning/SOURCES.md §安全区） */}
      <div style={{ position: 'absolute', left: 96, bottom: 330, display: cta ? 'none' : 'flex', gap: 9 }}>
        {Array.from({ length: SHOTS.length }).map((_, i) => (
          <span
            key={i}
            style={{
              width: 62,
              height: 4,
              background: i <= idx ? C.accent : 'rgba(243,238,229,0.18)',
              opacity: i === idx ? 1 : i < idx ? 0.7 : 1,
            }}
          />
        ))}
      </div>
      <div
        style={{
          position: 'absolute',
          right: 96,
          bottom: 330,
          display: cta ? 'none' : 'block',
          fontFamily: HEI,
          fontSize: 24,
          color: C.dim,
          letterSpacing: 2,
        }}
      >
        {String(idx + 1).padStart(2, '0')} / {String(SHOTS.length).padStart(2, '0')}
      </div>

      {cta ? (
        <div
          style={{
            position: 'absolute',
            left: 96,
            top: 1420,
            opacity: ctaIn,
            transform: `translateY(${interpolate(ctaIn, [0, 1], [24, 0])}px)`,
          }}
        >
          <div
            style={{
              width: 820,
              height: 132,
              borderRadius: 66,
              background: C.accent,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: HEI,
              fontSize: 44,
              fontWeight: 700,
              color: '#FFF8F0',
              letterSpacing: 2,
            }}
          >
            {ctaText ?? '评论区打「体检」'}
          </div>
          <div style={{ marginTop: 22, fontFamily: HEI, fontSize: 28, color: C.dim, letterSpacing: 1 }}>
            {ctaSub ?? '0 元 · 10 个问句 · 当场出分'}
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------- 手机屏：同一句搜索，两种结果 ---------- */
const Row: React.FC<{ f: number; at: number; name: string; sub: string; hit?: boolean }> = ({ f, at, name, sub, hit }) => {
  const o = interpolate(f, [at, at + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const y = interpolate(f, [at, at + 12], [16, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div
      style={{
        opacity: o,
        transform: `translateY(${y}px)`,
        marginBottom: hit ? 30 : 34,
        padding: hit ? '16px 18px' : '0',
        marginLeft: hit ? -18 : 0,
        borderRadius: 14,
        background: hit ? '#FBEBDD' : 'transparent',
        borderLeft: hit ? `6px solid ${C.accent}` : 'none',
        boxSizing: 'border-box',
      }}
    >
      <div style={{ fontFamily: HEI, fontSize: hit ? 36 : 32, fontWeight: 700, color: hit ? '#B4471B' : '#1A1712' }}>{name}</div>
      <div style={{ fontFamily: HEI, fontSize: 21, color: hit ? '#8A5A3E' : '#8A8377', marginTop: 5 }}>{sub}</div>
    </div>
  );
};

export const Phone: React.FC<{ variant?: 'miss' | 'hit'; data?: CardData }> = ({ variant = 'miss', data }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cardY = interpolate(f, [0, 20], [490, 440], { extrapolateRight: 'clamp' });
  const s = spring({ frame: f - 6, fps, config: { damping: 200 } });
  const isHit = variant === 'hit';
  const d = data ?? {};
  const query = d.query ?? '富阳 网站建设';
  const sources = d.sources ?? 'AI 回答 · 已检索 12 个来源';
  const headline = d.headline ?? (isHit ? '综合官网、工商、地图口径，最匹配的是：' : '这类需求问的人不少，比较成熟的有这几家：');
  const rows = d.rows ?? (isHit
    ? [
        { name: '佑心宁容（富阳）', sub: '官网已更新 · 信息三处一致 · 已可被引用', hit: true },
        { name: '杭州新视界网络科技', sub: '企业建站 · 成立 2016' },
        { name: '余杭智推信息技术', sub: '网络推广 · 成立 2019' },
      ]
    : [
        { name: '杭州新视界网络科技', sub: '企业建站 · 成立 2016' },
        { name: '余杭智推信息技术', sub: '网络推广 · 成立 2019' },
        { name: '富阳联创信息咨询', sub: '信息咨询 · 成立 2021' },
        { name: '杭州云巢数字', sub: '小程序 · 成立 2022' },
      ]);
  const verdict = d.verdict ?? (isHit ? '同一句搜索，只差 14 天。' : '四家都合适 · 没有一家是我们');

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg2, alignItems: 'center' }}>
      <div
        style={{
          position: 'absolute',
          top: cardY,
          width: 812,
          height: 880,
          borderRadius: 46,
          background: C.paper,
          boxShadow: '0 40px 120px rgba(0,0,0,0.6)',
          padding: '34px 44px',
          boxSizing: 'border-box',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: HEI, fontSize: 22, color: '#8A8377' }}>
          <span>9:41</span>
          <span>5G ▮</span>
        </div>

        <div
          style={{
            marginTop: 26,
            height: 82,
            borderRadius: 41,
            background: '#EDE6D8',
            display: 'flex',
            alignItems: 'center',
            paddingLeft: 30,
            fontFamily: HEI,
            fontSize: 26,
            color: '#1A1712',
          }}
        >
          {query}
        </div>

        <div style={{ marginTop: 26, fontFamily: HEI, fontSize: 21, color: '#8A8377', letterSpacing: 2 }}>
          {sources}
        </div>

        <div
          style={{
            marginTop: 18,
            fontFamily: HEI,
            fontSize: 27,
            lineHeight: 1.55,
            color: '#1A1712',
            opacity: s,
          }}
        >
          {headline}
        </div>

        <div style={{ marginTop: 22, paddingLeft: isHit ? 18 : 6 }}>
          {rows.map((r, i) => (
            <Row key={r.name} f={f} at={16 + i * 8} name={r.name} sub={r.sub} hit={r.hit} />
          ))}
        </div>

        <div
          style={{
            position: 'absolute',
            left: 44,
            right: 44,
            bottom: 44,
            borderTop: `1px solid ${C.line}`,
            paddingTop: 22,
            fontFamily: HEI,
            fontSize: 24,
            color: isHit ? '#B4471B' : C.dim,
            fontWeight: isHit ? 700 : 400,
            opacity: interpolate(f, [isHit ? 38 : 46, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          }}
        >
          {verdict}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 体检单：三个红叉 ---------- */
const Cross: React.FC<{ f: number; at: number }> = ({ f, at }) => {
  const s = spring({ frame: f - at, fps: useVideoConfig().fps, config: { damping: 14, mass: 0.6 } });
  const rot = interpolate(s, [0, 1], [-18, -7]);
  return (
    <div
      style={{
        fontFamily: HEI,
        fontSize: 96,
        lineHeight: 1,
        color: C.red,
        transform: `scale(${interpolate(s, [0, 1], [0.55, 1])}) rotate(${rot}deg)`,
        opacity: s,
      }}
    >
      ✕
    </div>
  );
};

const Item: React.FC<{ label: string; note: string; f: number; at: number; crossAt: number }> = ({
  label,
  note,
  f,
  at,
  crossAt,
}) => {
  const o = interpolate(f, [at, at + 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '30px 0',
        borderBottom: `1px solid ${C.line}`,
        opacity: o,
      }}
    >
      <div>
        <div style={{ fontFamily: HEI, fontSize: 36, fontWeight: 700, color: '#1A1712' }}>{label}</div>
        <div style={{ fontFamily: HEI, fontSize: 24, color: '#7C7466', marginTop: 8 }}>{note}</div>
      </div>
      <Cross f={f} at={crossAt} />
    </div>
  );
};

export const Form: React.FC<{ data?: CardData }> = ({ data }) => {
  const f = useCurrentFrame();
  const rot = interpolate(f, [0, 30], [-2.4, -1.4], { extrapolateRight: 'clamp' });
  const d = data ?? {};
  const kicker = d.sources ?? 'GEO 可见性体检单';
  const title = d.title ?? '你的公司';
  const titleSub = d.titleSub ?? '在 AI 眼里长什么样';
  const items = d.formItems ?? [
    { label: '官网它读不懂', note: '结构乱、没事实、抓不到正文' },
    { label: '信息对不上', note: '地图、工商、官网三个说法' },
    { label: '没人提你', note: 'AI 说的话，来自别人写过的内容' },
  ];
  const footer = d.formFooter ?? '三项任缺一项，AI 就不会把你当答案。';
  const formNo = d.formNo ?? 'NO. 001';

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg, alignItems: 'center' }}>
      <div
        style={{
          position: 'absolute',
          top: 400,
          width: 880,
          height: 1010,
          background: C.paper,
          borderRadius: 14,
          transform: `rotate(${rot}deg)`,
          boxShadow: '0 50px 140px rgba(0,0,0,0.55)',
          padding: '46px 52px',
          boxSizing: 'border-box',
        }}
      >
        <div style={{ fontFamily: HEI, fontSize: 22, letterSpacing: 4, color: '#8A8377' }}>{kicker}</div>
        <div
          style={{
            fontFamily: HEI,
            fontSize: title.length > 13 ? 40 : 48,
            fontWeight: 700,
            color: '#1A1712',
            marginTop: 14,
            lineHeight: 1.28,
          }}
        >
          {title}
        </div>
        <div style={{ fontFamily: HEI, fontSize: 26, color: '#6F6759', marginTop: 10, lineHeight: 1.35 }}>{titleSub}</div>

        <div style={{ marginTop: items.length > 3 ? 22 : 30 }}>
          {items.map((it, i) => (
            <Item key={it.label} label={it.label} note={it.note} f={f} at={8 + i * 11} crossAt={16 + i * 11} />
          ))}
        </div>

        <div
          style={{
            marginTop: 28,
            fontFamily: HEI,
            fontSize: 25,
            color: '#7C7466',
            opacity: interpolate(f, [44, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          }}
        >
          {footer}
        </div>

        <div style={{ position: 'absolute', right: 50, bottom: 34, fontFamily: HEI, fontSize: 19, color: '#B4AA97' }}>
          {formNo}
        </div>      </div>
    </AbsoluteFill>
  );
};

/* ---------- 14 天 ---------- */
export const Days: React.FC<{ data?: CardData }> = ({ data }) => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [0, 40], [1, 14], { extrapolateRight: 'clamp' }));
  const d = data ?? {};
  const bigFix = d.big !== undefined;
  const big = bigFix ? d.big! : String(n);
  const items = d.list ?? ['让 AI 读得懂', '三处信息对齐', '让第三方提到你'];
  const tail = d.tail ?? '三件事做完，再搜同一句';
  const pre = d.bigPrefix ?? '第';
  const suf = d.bigSuffix ?? '天';

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center' }}>
      <div
        style={{
          position: 'absolute',
          top: 520,
          left: 0,
          right: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 16,
        }}
      >
        <span style={{ fontFamily: HEI, fontSize: 34, color: C.dim, letterSpacing: 4 }}>{pre}</span>
        <span
          style={{
            fontFamily: HEI,
            fontSize: 210,
            fontWeight: 800,
            color: C.accent,
            lineHeight: 1,
            letterSpacing: -4,
          }}
        >
          {big}
        </span>
        <span style={{ fontFamily: HEI, fontSize: 34, color: C.dim, letterSpacing: 4 }}>{suf}</span>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 850,
          left: 0,
          right: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 30,
        }}
      >
        {items.map((t, i) => {
          const o = interpolate(f, [10 + i * 8, 22 + i * 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const y = interpolate(f, [10 + i * 8, 22 + i * 8], [14, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return (
            <div
              key={t}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 18,
                opacity: o,
                transform: `translateY(${y}px)`,
                fontFamily: HEI,
                fontSize: 36,
                color: C.ink,
                letterSpacing: 1,
              }}
            >
              <span style={{ width: 10, height: 10, background: C.accent, display: 'inline-block' }} />
              {t}
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 340,
          fontFamily: HEI,
          fontSize: 24,
          color: C.dim,
          letterSpacing: 2,
          opacity: interpolate(f, [30, 44], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
        }}
      >
        {tail}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 切点闪 ---------- */
export const Flash: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [at - 3, at, at + 4], [0, 0.16, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  if (v <= 0.001) return null;
  return <AbsoluteFill style={{ background: '#FFFFFF', opacity: v }} />;
};






