import React from 'react';
import {Composition} from 'remotion';
import {MapScene, MapProps} from './MapScene';
const defaults: MapProps = {base: 'base.jpg', layers: [], labels: [], focus: [960, 540], zoom: [1.05, 1.2], seconds: 5};
export const Root: React.FC = () => (
  <Composition id="MapScene" component={MapScene as any} width={1920} height={1080} fps={25}
    durationInFrames={125} defaultProps={defaults}
    calculateMetadata={({props}: any) => ({durationInFrames: Math.round((props.seconds || 5) * 25)})} />
);
