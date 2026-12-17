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
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(30, Math.round((props as ShortProps).duration * 30)),
    })}
  />
  </>
);
