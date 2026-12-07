import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate } from 'remotion';
import { SHOTS, TOTAL } from './geo-shots';
import { GeoFrame, C } from './GeoFrame';
import { Open, Assert, Step, Scale, Cols, Flow, Outro } from './Scenes';

/** 暖白闪：只盖硬切两侧 5 帧 */
const Flash: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [at - 5, at, at + 5], [0, 0.45, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  if (v <= 0.001) return null;
  return <AbsoluteFill style={{ background: C.paperHi, opacity: v }} />;
};

const CUTS = SHOTS.slice(1).map((s) => s.from);
const LEAD = 6; // 每页旁白起播帧（画面先入，声音后到）

export const GeoFilm: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <GeoFrame>
        {SHOTS.map((s, i) => (
          <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
            {s.kind === 'open' && <Open brand={s.brand} sub={s.sub} />}
            {s.kind === 'assert' && <Assert lines={s.lines} accent={s.accent} />}
            {s.kind === 'step' && <Step no={s.no} title={s.title} note={s.note} />}
            {s.kind === 'scale' && <Scale title={s.title} labels={s.labels} cur={s.cur} />}
            {s.kind === 'cols' && <Cols title={s.title} cols={s.cols} />}
            {s.kind === 'flow' && <Flow title={s.title} steps={s.steps} />}
            {s.kind === 'outro' && <Outro brand={s.brand} cmd={s.cmd} note={s.note} />}
          </Sequence>
        ))}
      </GeoFrame>

      {CUTS.map((c) => <Flash key={c} at={c} />)}

      {/* 旁白：音轨就是时间线，每页第 6 帧起播 */}
      {SHOTS.map((s, i) => (
        <Sequence key={'v' + i} from={s.from + LEAD} durationInFrames={s.to - s.from - LEAD}>
          <Audio src={staticFile(`voice/n0${i + 1}.mp3`)} volume={1} />
        </Sequence>
      ))}

      {/* 音效：只做转场垫底，不抢人声 */}
      <Sequence from={0} durationInFrames={90}>
        <Audio src={staticFile('audio/whoosh-big.mp3')} volume={0.3} />
      </Sequence>
      <Sequence from={14} durationInFrames={90}>
        <Audio src={staticFile('audio/impact-cine.mp3')} volume={0.24} />
      </Sequence>
      {CUTS.map((c, i) => (
        <Sequence key={'w' + i} from={Math.max(0, c - 2)} durationInFrames={60}>
          <Audio src={staticFile('audio/whoosh-fast.mp3')} volume={0.18} />
        </Sequence>
      ))}
      <Sequence from={SHOTS[5].from + 60} durationInFrames={90}>
        <Audio src={staticFile('audio/sparkle.mp3')} volume={0.1} />
      </Sequence>
      <Sequence from={TOTAL - 84} durationInFrames={110}>
        <Audio src={staticFile('audio/riser-cine.mp3')} volume={0.24} />
      </Sequence>
      <Sequence from={TOTAL - 66} durationInFrames={110}>
        <Audio src={staticFile('audio/impact-cine.mp3')} volume={0.44} />
      </Sequence>
    </AbsoluteFill>
  );
};
