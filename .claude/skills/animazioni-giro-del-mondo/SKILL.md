---
name: animazioni-giro-del-mondo
description: Sceglie e realizza animazioni che migliorano un video Mappamondo (giro del mondo, vero o falso) senza snaturarlo. Usala quando monti, migliori o aggiungi animazioni all'atlante del motore.
---

# Animazioni che migliorano il giro del mondo

Il formato resta il nostro: volo sul globo/atlante tappa per tappa, foto della cosa,
Italia alla fine. Questa skill è un **catalogo di trucchi visti nei canali migliori**
(Geomappe, Gliarchivi01, MarquesduMonde, GeoStorie), da usare **solo dove servono
alla frase che la voce sta dicendo**. Non copiare mai la loro grafica: prendi
l'idea, rifalla con i nostri colori e il nostro stile.

## La regola d'oro
Un'animazione entra solo se risponde SÌ a tutte e tre:
1. **Fa capire meglio o più in fretta** quello che dice la voce in quel momento?
2. **Lascia la foto intera e al centro** (niente coperture, niente tagli)?
3. **Il video resta bello e pulito** (non più confuso, non più lento)?
Massimo 1 trucco "speciale" per tappa. Il resto è il volo normale.

## Catalogo (cosa, quando sì, quando no)

| Trucco | Quando migliora il nostro video | Quando NO |
|---|---|---|
| **Foglio "progetto"**: sfondo blu con griglia a quadretti, linee bianche che si disegnano come un disegno tecnico | Apertura del video (titolo che si disegna), tappe con misure: il ponte più lungo, la torre più alta, la nave più grande. Si disegna la sagoma con le quote | Per tutto il video: la mappa vera resta la base |
| **Volo con rotta**: linea tratteggiata tra le tappe, aereo/punto che la segue, km che salgono | Sempre tra due tappe lontane: dà il senso del viaggio | Tappe vicinissime (salta i km) |
| **Paese che si riempie**: colore pieno o bandiera che sventola dentro i confini + nome scritto dentro | All'arrivo su ogni paese/regione (le regioni vanno DELINEATE, non solo un punto) | Paesi minuscoli: usa cerchio + etichetta |
| **Parola = immagine**: ogni frase ha il suo elemento, che entra sulla parola giusta (tempi parola per parola della voce) | Sempre: è la base della qualità | — |
| **Annotazioni sulla foto**: cerchi, frecce, numeri che si disegnano sui dettagli ("8 torri" → 8 cerchietti) | Quando la voce cita un dettaglio contabile o visibile | Foto piccole o confuse |
| **Oblò / lente**: cerchio sopra la mappa con la foto dentro, intera (contain) | Per mostrare la cosa restando "sul posto" | Foto verticali lunghe (usa la cartolina) |
| **Cartellone del numero**: box in alto con il numero che cresce (km, anni, persone, €) | Ogni volta che la voce dice un numero importante | Più di un numero alla volta |
| **Confronto di grandezza**: la sagoma di un paese spostata sopra un altro, area vera ("grande 3 volte l'Italia") | Quando si confrontano dimensioni | Se il confronto non è nel testo |
| **Strumenti di misura**: termometro, pluviometro, barre, bilancia che si riempiono | Due numeri da confrontare (caldo/freddo, pioggia, prezzo) | Numeri singoli |
| **Frecce/flussi animati**: venti, correnti, fiumi, migrazioni che scorrono sulla mappa | Per spiegare un "perché" in mezza frase | Come decorazione |
| **Conto alla rovescia 5→1** con il #1 nascosto fino alla fine | Video classifica | Giro del mondo normale |
| **Schermo diviso VERO/FALSO** (verde a sinistra, rosso a destra, linea tratteggiata, la metà giusta si allarga) | Vero o falso: durante la pausa per indovinare | — |
| **Finale Italia**: zoom sull'Italia che si accende, tricolore che la riempie, 3-5 cose in fila | Sempre nei giri del mondo | — |
| **Domanda a metà video** (scritta + voce) | Una volta, a metà, per i commenti | Più di una volta |

## Come si fa (Remotion, nel motore)
- Mappe: skill `remotion-maps` (static-map o MapLibre); nel motore c'è già
  l'atlante (`video/src/Globe.tsx`, `Geo.tsx`): aggiungi, non riscrivere.
- Testo e linee che si disegnano, evidenziazioni: `remotion-markup`
  (text-highlights, transitions, effects, measuring-text).
- Sottotitoli parola per parola: `remotion-captions`. La voce Edge dà i tempi di
  ogni parola (boundary WordBoundary).
- Disegno che si traccia: `<path pathLength={1} strokeDasharray="1 1"
  strokeDashoffset={1-p}>`. Foglio progetto: pattern SVG a quadretti
  (`<pattern>` 40px, linee #ffffff22) su blu #1d4f91 + linee bianche 3px.
- Area vera per i confronti: `geoRotation` di d3-geo sposta la sagoma sulla sfera.
- Non usare rotateY/perspective CSS (fotogrammi tagliati con il render in
  parallelo): usa scaleX. Per il 3D: `@remotion/three` con `--gl=swangle`.

## Regole del motore (sempre)
- Ogni trucco nuovo = aggiunta con un **interruttore** nel copione o nel config,
  spento di default (`docs/regole-motore.md`). Mai cambiare quello che c'è.
- Prova con il workflow `monta.yml` (input `prova`), guarda i fotogrammi:
  foto intera, niente sovrapposizioni (layoutNoOverlap), niente nella zona
  dei pulsanti in basso (ultimi ~350 px) e del titolo in alto.
- Il video deve restare nel ritmo: se un trucco allunga la tappa oltre 6 s,
  toglilo.
