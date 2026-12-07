import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate } from 'remotion';
import { SHOTS, TOTAL, PAGES, pageOf } from './timeline';
import { Frame2, C } from './Frame2';
import { Host, Hook, Mech, BigNum, Step, Scale, Reasons, HostOut } from './Scenes2';

const Flash: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [at - 5, at, at + 5], [0, 0.4, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  if (v <= 0.001) return null;
  return <AbsoluteFill style={{ background: C.paperHi, opacity: v }} />;
};

const CUTS = SHOTS.slice(1).map((s) => s.from);
const LEAD = 6;
const VOICE = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8'];

export const GeoFilm2: React.FC = () => {
  const frame = useCurrentFrame();
  const page = pageOf(frame);
  const shot = SHOTS[page];
  const p = (frame - shot.from) / Math.max(1, shot.to - shot.from);

  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <Frame2 page={page} pages={PAGES} total={TOTAL} p={p}>
        {SHOTS.map((s, i) => (
          <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
            {s.kind === 'host' && <Host clip={s.clip} caption={s.caption} tag={s.tag} />}
            {s.kind === 'hook' && <Hook lines={s.lines} accent={s.accent} />}
            {s.kind === 'mech' && <Mech title={s.title} />}
            {s.kind === 'bignum' && <BigNum title={s.title} target={s.target} unit={s.unit} note={s.note} />}
            {s.kind === 'step' && <Step no={s.no} title={s.title} note={s.note} icon={s.icon} />}
            {s.kind === 'scale' && <Scale title={s.title} labels={s.labels} cur={s.cur} />}
            {s.kind === 'reasons' && <Reasons title={s.title} items={s.items} />}
            {s.kind === 'hostout' && <HostOut clip={s.clip} caption={s.caption} cmd={s.cmd} note={s.note} />}
          </Sequence>
        ))}
      </Frame2>

      {CUTS.map((c) => <Flash key={c} at={c} />)}

      {/* 旁白：每页第 6 帧起播，音轨即时间线 */}
      {SHOTS.map((s, i) => (
        <Sequence key={'v' + i} from={s.from + LEAD} durationInFrames={s.to - s.from - LEAD}>
          <Audio src={staticFile(`voice2/${VOICE[i]}.mp3`)} volume={1} />
        </Sequence>
      ))}

      {/* 音效只垫转场，不抢人声；数字人镜头不加 whoosh */}
      {CUTS.map((c, i) => (
        SHOTS[i + 1].kind === 'host' || SHOTS[i + 1].kind === 'hostout' ? null : (
          <Sequence key={'w' + i} from={Math.max(0, c - 2)} durationInFrames={50}>
            <Audio src={staticFile('audio/whoosh-fast.mp3')} volume={0.14} />
          </Sequence>
        )
      ))}
      <Sequence from={SHOTS[2].from} durationInFrames={60}>
        <Audio src={staticFile('audio/pop.mp3')} volume={0.12} />
      </Sequence>
      <Sequence from={TOTAL - 62} durationInFrames={80}>
        <Audio src={staticFile('audio/impact-cine.mp3')} volume={0.3} />
      </Sequence>
    </AbsoluteFill>
  );
};
