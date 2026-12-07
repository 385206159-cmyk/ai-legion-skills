import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile } from 'remotion';
import { SHOTS, CUTS, TOTAL } from './timeline';
import { C, Host, Phone, Form, Days, Flash } from './Scenes';

export const DramaFilm: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {SHOTS.map((s, i) => (
        <Sequence key={s.id} from={s.from} durationInFrames={s.to - s.from}>
          {s.kind === 'host' ? (
            <Host
              clip={s.clip as string}
              who={s.who as string}
              line={s.line as string}
              note={s.note}
              cta={s.cta}
              ctaText={s.ctaText}
              ctaSub={s.ctaSub}
              idx={i}
              zoom={s.zoom}
              flip={s.flip}
            />
          ) : null}
          {s.kind === 'phone' ? <Phone variant={s.variant} data={s.data} /> : null}
          {s.kind === 'form' ? <Form data={s.data} /> : null}
          {s.kind === 'days' ? <Days data={s.data} /> : null}
          {s.audio ? <Audio src={staticFile(`drama/${s.audio}.mp3`)} /> : null}
        </Sequence>
      ))}

      {CUTS.map((c) => (
        <Flash key={c} at={c} />
      ))}

      {CUTS.map((c, i) => (SHOTS[i + 1].kind === 'host' ? null : (
        <Sequence key={'w' + c} from={Math.max(0, c - 2)} durationInFrames={46}>
          <Audio src={staticFile('audio/whoosh-fast.mp3')} volume={0.12} />
        </Sequence>
      )))}

      <Sequence from={SHOTS[7].from} durationInFrames={70}>
        <Audio src={staticFile('audio/pop.mp3')} volume={0.1} />
      </Sequence>
      <Sequence from={TOTAL - 90} durationInFrames={90}>
        <Audio src={staticFile('audio/impact-cine.mp3')} volume={0.18} />
      </Sequence>
    </AbsoluteFill>
  );
};

