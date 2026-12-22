import React from 'react';
import {Composition, Still} from 'remotion';
import {Short, ShortProps, defaultProps} from './Short';
import {Cover, defaultCover} from './Cover';

export const Root: React.FC = () => (
  <>
  <Still id="Cover" component={Cover} width={1080} height={1920} defaultProps={defaultCover} />
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={defaultProps}
    calculateMetadata={({props}) => {
      const fps = (props as ShortProps).fps || 30;  // Gio 22/12: montaggio.fps nel config del canale (60 = più fluido)
      return {fps, durationInFrames: Math.max(fps, Math.round((props as ShortProps).duration * fps))};
    }}
  />
  </>
);
