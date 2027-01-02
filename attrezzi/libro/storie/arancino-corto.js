// Short verticale preso da "Arancino": dal secondo 44 al 74 della canzone (i bambini salgono + primo ritornello). Scene verticali in arancino.js
import * as A from './arancino.js'; const A0=44; export const DUR=30,TEMPI={DUR,INIZIO:A0,BASE:'arancino',SCENE:A.TEMPI.SCENE.map(([n,a,b])=>[n,a-A0,b-A0])}; export const disegna=t=>A.disegna(t>=200?t:t+A0);
