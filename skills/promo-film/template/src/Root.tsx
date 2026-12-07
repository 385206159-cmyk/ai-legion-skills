import { Composition } from 'remotion';
import { AIFL_TOTAL } from './aifl/Main';
import { ThemedFilm } from './themes/ThemedFilm';
import { GeoFilm } from './geo/GeoFilm';
import { TOTAL } from './geo/geo-shots';
import { GeoFilm2 } from './geo2/Film2';
import { TOTAL as TOTAL2 } from './geo2/timeline';
import { DramaFilm } from './drama/Film';
import { TOTAL as DRAMA_TOTAL } from './drama/timeline';

export const Root: React.FC = () => {
  return (
    <>
      <Composition
        id="AiflPromo"
        component={ThemedFilm}
        defaultProps={{ theme: 'ink-press' }}
        durationInFrames={AIFL_TOTAL}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="GeoVertical"
        component={GeoFilm}
        durationInFrames={TOTAL}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="GeoV2"
        component={GeoFilm2}
        durationInFrames={TOTAL2}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="DramaAd"
        component={DramaFilm}
        durationInFrames={DRAMA_TOTAL}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
