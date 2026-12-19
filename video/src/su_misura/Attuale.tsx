// Segnaposto: al montaggio il motore copia qui l'animazione su misura del copione (campo "su_misura").
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {SuMisuraProps} from './kit';

export const Attuale: React.FC<SuMisuraProps> = () => <AbsoluteFill style={{background: '#111'}} />;
