# Guida alle inquadrature (video verticali 9:16, 2D e 3D)

Le foto di esempio sono in `esempi/inquadrature/` e il numero tra parentesi rimanda alla foto. Il codice è in
`code/three/camera.ts` per il 3D e in `code/remotion-2d/Camera2D.tsx` per il 2D.

## 1. Le 10 regole che non si rompono mai

1. **Il soggetto si vede sempre.** Prima del render ogni inquadratura passa da `occlusion()` e deve dare 0. Se è coperta si usa `clearShot()` (22, 23). Una camera dentro un muro o dentro una casa dà schermo nero o marrone: è l'errore più comune.
2. **Gli occhi stanno sul terzo alto**, a circa il 38% dell'altezza dall'alto. Sopra ci va il titolo, sotto il corpo e i sottotitoli. Nel primo piano si scende al 44% così il cappello non viene tagliato.
3. **Le zone sicure del 9:16.** Lo 0-12% in alto è per titolo e HUD, il 70-85% in basso è per i sottotitoli, e l'85-100% è coperto dai bottoni di YouTube e TikTok. La faccia non deve mai stare in queste zone (21 = errore).
4. **In verticale il limite è la larghezza.** Il campo orizzontale è solo il 56% di quello verticale. Una persona larga 1 m a fov 50 entra intera solo da circa 2,1 m in su. Due persone affiancate non ci stanno, quindi si riprendono di sbieco (16).
5. **Mai la stessa inquadratura per più di 2-3 secondi.** Si cambia piano, angolo o lato, oppure si muove la camera (push, orbita, carrello). Anche una camera "ferma" fa un push del 3-8%.
6. **Si parte larghi e si stringe**: campo lungo per dire dove siamo, poi piano medio per l'azione, poi primo piano per l'emozione. Si torna larghi solo per rivelare qualcosa o per chiudere.
7. **Regola dei 180°.** In un dialogo la camera resta sempre dallo stesso lato della linea immaginaria tra i due personaggi (`bestSide()` una volta per scena). Se si passa dall'altra parte, lo spettatore crede che si siano scambiati di posto.
8. **Lead room.** Si lascia spazio davanti a dove il personaggio guarda o cammina (20). Chi corre verso destra sta a sinistra del quadro.
9. **Mai tagliare** alle articolazioni (collo, gomiti, ginocchia, caviglie) né la cima della testa nei piani medi. I tagli si fanno a metà del busto, a metà della coscia o sotto il mento (solo nell'ECU).
10. **Ogni inquadratura ha un motivo.** Prima di sceglierla si risponde a "cosa deve capire o sentire lo spettatore adesso?" (tabella al punto 6).

## 2. Piani (quanto è grande il soggetto)

| Codice | Nome | Cosa si vede | Quando | Foto |
|---|---|---|---|---|
| EWS | campo lunghissimo / establishing | il luogo, personaggio minuscolo | apertura, cambio di luogo, finale, solitudine | 00 |
| WS | campo lungo | tutto il corpo piccolo + ambiente | inizio scena, chi c'è e dove | 01 |
| FS | figura intera | piedi-testa | azioni, corse, salti, balli, gag fisiche | 02 |
| MLS | piano americano | dalle ginocchia | gesti + ambiente, due che si muovono | 03 |
| MS | piano medio | dalla vita | il piano standard per parlare | 04 |
| MCU | mezzo primo piano | dal petto | dialogo intimo, reazioni | 05 |
| CU | primo piano | testa e spalle | emozione, battuta chiave, reazione forte | 06 |
| ECU | primissimo piano / dettaglio | occhi, bocca, un oggetto | shock, tensione, indizio | 07 |
| INSERT | dettaglio di un oggetto | il cartello, il prezzo, il telefono | informazione da leggere | — |

Nel codice si scrive `frame(soggetto, { size: "MS" })`. Il kit calcola la distanza in base sia all'altezza sia alla
larghezza: in 9:16 è quasi sempre la larghezza a decidere. Se servirebbe stare così vicini da entrare nel personaggio,
il kit resta fuori e stringe il fov da solo.

## 3. Angoli (da dove guarda la camera)

| Codice | Nome | Effetto | Foto |
|---|---|---|---|
| eye | altezza occhi | neutro, il default | — |
| low | dal basso (-18°) | forte, eroico, minaccioso | 08 |
| worm | rasoterra (-43°) | gigante, epico, comico | 09 |
| high | dall'alto (+23°) | piccolo, debole, in pericolo | 10 |
| bird | a piombo (77°) | mappa, schema, folla, finale | 11 |
| dutch | inclinata (12°) | qualcosa non va: tensione, follia | 12 |

E il lato (`side`): frontale (0) è piatto e si usa poco. Tre quarti (±0.6) è il più naturale (13). Profilo (±1.57)
va per camminate e confronti (14). Da dietro (3.0-3.14) si usa per scoprire, arrivare o per il mistero (15).

## 4. Inquadrature con più personaggi

- **Two shot** (16): `twoShot(a, b, side)`. Di sbieco (skew 0.4), personaggi a 1,5-3 m l'uno dall'altro. Se sono più lontani, si alternano i singoli.
- **Over the shoulder (OTS)** (17): `overShoulder(chi ascolta, chi parla, side)`. La spalla di chi ascolta sta nel bordo del quadro, a fuoco c'è la faccia di chi parla.
- **Controcampo (reverse)** (18): l'OTS opposto, con lo **stesso** `side` per tutta la scena (regola dei 180°).
- **Soggettiva / POV** (19): `pov(personaggio, punto)`. Si nasconde la testa del personaggio, se no la camera è dentro la testa e lo schermo è nero.
- **Reaction shot**: CU di chi ascolta mentre l'altro parla. È spesso più forte della faccia di chi parla.
- **Schema base di un dialogo**: WS (dove sono) → two shot → OTS A / OTS B alternati → CU sulla battuta più forte → WS o two shot per chiudere.

## 5. Obiettivo (fov)

| fov | Effetto | Quando | Foto |
|---|---|---|---|
| 70-90 | grandangolo: tanto spazio, profondità, distorce un po' | azione, comicità, ambienti stretti, camera vicina che corre | 24 |
| 40-55 | normale | quasi tutto | — |
| 15-30 | teleobiettivo: sfondo schiacciato e grande, poca profondità | ritratti eleganti, distanza, "spiare", sfondo enorme (luna, palazzo) | 25 |

Il **dolly zoom** (26) si ottiene allargando il fov mentre la camera si allontana: il soggetto resta uguale e lo sfondo
cresce. Si usa per la rivelazione e la vertigine.

## 6. Quale inquadratura per quale momento

| Momento della storia | Inquadratura | Movimento |
|---|---|---|
| Aggancio (primo secondo) | CU o ECU sul fatto strano, oppure EWS spettacolare | crash zoom o push veloce |
| Presentare il luogo | EWS / drone | gru che scende o orbita lenta |
| Presentare il personaggio | da WS a MS | carrello che segue, poi push |
| Spiegare la regola o l'oggetto | INSERT / ECU dell'oggetto + MS della reazione | push lento |
| Dialogo | two shot → OTS alternati → CU | quasi fermi, push leggero |
| Tensione che sale | CU sempre più stretti, dutch | push lento continuo |
| Rivelazione / shock | crash zoom su CU, oppure dolly zoom | crash zoom + hit stop |
| Azione / corsa | FS / WS di lato o da dietro, grandangolo | tracking (segue), camera a mano |
| Momento clou (salto, esplosione) | WS low angle | slow motion + orbita (bullet time) |
| Comicità | FS frontale fisso + reaction CU | stacco secco, zoom comico |
| Personaggio piccolo o in pericolo | high angle / bird | gru che sale |
| Personaggio potente o eroico | low / worm | orbita dal basso |
| Finale | EWS (si allontana) oppure CU sul dettaglio del mistero | pull out / gru che sale / iris out |

## 7. Movimenti di camera (`camera.ts`)

- `push(shot, k, 0.2)`: avvicinamento lento (tensione, attenzione). `push` con valore negativo fa il pull out (rivelazione).
- `orbit(shot, angolo)`: gira attorno (eroe, momento figo, freeze frame).
- `crane(shot, k, salita)`: gru, sale e guarda giù (finale, rivelare la folla).
- `blend(a, b, k)`: carrello morbido da un'inquadratura all'altra.
- `dollyZoom`, `crashZoom`, `shake` (impatti: ampiezza 0,05-0,3 m, si calma con decay 4-8).
- Tracking: si ricalcola `frame()` a ogni fotogramma sulla posizione del personaggio. Per inseguire, il lato è 3.0 (da dietro) o 1.57 (di lato).
- Whip pan (frusta): `blend` in 6-8 fotogrammi + mosso direzionale (`FxState.dir`) + suono whoosh.
- In 2D si usano le stesse idee con `frame2D`, `blend2D`, `push2D`, `crash2D`, `shake2D` e la `Parallax` (sfondo lento, primo piano veloce).

## 8. Ritmo dei tagli (Shorts)

- Si cambia inquadratura ogni 1,5-3 s nell'aggancio e nell'azione, ogni 3-5 s nelle spiegazioni.
- Si taglia **sull'azione**: il gesto inizia in un'inquadratura e finisce nella successiva. È lo stacco più invisibile.
- Si taglia **sulla parola**: lo stacco cade su una parola forte del narratore (il json dei tempi delle parole dà il momento esatto).
- Non si taglia tra due inquadrature quasi uguali (stesso piano, stesso angolo): si cambia almeno di 2 taglie o di 30°.

## 9. Controllo prima del render (obbligatorio)

1. Si fa un foglio di foto, 1 fotogramma al secondo, e lo si guarda tutto.
2. Per ogni foto ci si chiede:
   - si vede la faccia o l'azione?
   - è coperta?
   - il titolo o i sottotitoli coprono gli occhi?
   - la testa è tagliata?
   - la camera è dentro qualcosa (nero o marrone)?
3. Sulle camere ferme si fa girare `occlusion()` all'inizio, a metà e alla fine dell'inquadratura, perché i personaggi si muovono.
4. Comparse che passano davanti per un attimo vanno bene. Se coprono il soggetto per più di 0,3 s, si spostano o si nascondono.
5. Nei mondi pieni (città, foreste) si fa una mappa testuale dall'alto prima di scegliere dove mettere le camere.
