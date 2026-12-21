# Guida agli effetti (2D e 3D)

Ogni effetto qui ha:
- cosa fa;
- quando usarlo;
- come si fa in 3D (Three.js) e in 2D (Remotion/CSS);
- il suono che lo accompagna;
- la durata giusta.

Il codice sta in `code/three/fx.ts` (post-processing), `code/three/timewarp.ts` (effetti di tempo),
`code/three/camera.ts` (movimenti) e `code/remotion-2d/Camera2D.tsx` (2D). Un esempio completo con tutti gli effetti
è nel repo blox-serie, in `progetti/serie/src/vetrina/` (video "vetrina effetti", 24 effetti in 2:10).

## Regole d'uso (valgono sempre)

1. **Un effetto forte ogni 3-5 secondi**, sempre legato a un'azione o a una parola della storia. Mai un effetto "tanto per".
2. **Mai lo stesso effetto forte 3 volte di fila.** Va variato. Lo stesso effetto si può ripetere come "firma" del canale (per esempio il freeze frame con il nome del personaggio), ma solo nello stesso punto della struttura.
3. **Ogni effetto ha il suo suono**, sincronizzato al fotogramma. Il suono ha pochi bassi (passa-alto ~150 Hz) e **la voce resta sempre più alta** (ducking).
4. **Gli effetti servono la storia.** Se un effetto copre la faccia nel momento della battuta, si toglie. Se un video tranquillo (spiegazioni, mappe) non ne ha bisogno, se ne usano pochi: movimenti di camera, testi animati, qualche zoom.
5. **Gli effetti di tempo** (freeze, rewind, slow motion, hit stop) cambiano solo il "tempo del mondo". Camera, titoli e sottotitoli vanno a tempo vero.
6. **Durate:**
   - impatto: 2-6 fotogrammi;
   - zoom e frusta: 6-10 fotogrammi;
   - freeze e slow motion: 1-2,5 s;
   - mai più di 3 s di "effetto" senza che la storia vada avanti.

## A. Effetti di TEMPO

| Effetto | Cosa fa | Quando | 3D | 2D | Suono |
|---|---|---|---|---|---|
| FREEZE FRAME | il mondo si ferma, la camera gira o resta, appare una scritta | presentare un personaggio ("Questo sono io."), esplosione, momento assurdo | `freeze(at, hold)` + `orbit` + desaturazione `sat 0.7` | stessa idea: il tempo delle animazioni si ferma, `push2D` continua | "ding" cristallino / record scratch |
| REWIND | il mondo torna indietro, effetto VHS | "facciamo un passo indietro", spiegare come si è arrivati lì | `rewind()` + `fx.vhs = 1` | tempo all'indietro + linee VHS CSS | nastro che si riavvolge |
| SLOW MOTION | tutto rallenta | caduta, salto, calcio, schizzo | `slowmo(a, b, 0.25)` | stesso | whoosh lento, suono grave |
| SPEED RAMP | veloce → lentissimo nel clou → veloce | azione, salto di un ostacolo | `speedRamp(centro)` | stesso | whoosh che si allunga e poi riparte |
| BULLET TIME | quasi fermo e la camera gira attorno di 90-180° | il momento più figo del video | `slowmo(…, 0.03)` + `orbit` | parallasse che ruota (2.5D) | riser + boom |
| HIT STOP | blocco di 3-6 fotogrammi sul colpo | pugno, schiaffo, botta comica, oggetto che cade | `hitStop([t])` + `shake` + flash | stesso | impatto secco |
| TIME LAPSE | il tempo vola (nuvole, ombre, luci) | "dopo 3 ore…", attesa | luce/cielo con tempo ×50 | sfondo che scorre veloce | tic-tac accelerato |

## B. Effetti di CAMERA

| Effetto | Cosa fa | Quando | Come | Suono |
|---|---|---|---|---|
| CAMERA SHAKE | trema | esplosione, botta, passi di un gigante, paura | `shake(shot, t, 0.15, 6)` / `shake2D` | boato leggero |
| CRASH ZOOM | zoom violento in 5 fotogrammi | rivelazione, shock, "COSA?!" | `crashZoom` + `fx.zoom` (mosso radiale) / `crash2D` | whoosh + impatto o vine boom |
| WHIP PAN | frusta laterale con mosso | cambio di luogo o di persona, "intanto…" | `blend` in 6-8 fotogrammi + `fx.dir` / `Camera2D blur` | whoosh veloce |
| DOLLY ZOOM | soggetto fermo e sfondo che cresce | rivelazione terribile, vertigine | `dollyZoom` | riser dissonante |
| PUSH IN / PULL OUT | avvicina lento / allontana | tensione / rivelazione del contesto | `push` (negativo = pull out) | drone che sale |
| ORBIT | giro attorno | eroe, momento figo, freeze | `orbit` | whoosh lungo |
| DRONE / CRANE | dall'alto, sale o scende | inizio, luogo, finale | `crane` | vento leggero |
| TRACKING | segue chi corre | inseguimenti, camminate | `frame()` a ogni fotogramma, side 3.0 o 1.57 | passi |
| DUTCH | camera storta | follia, sogno, ubriaco, horror | `angle: "dutch"` | — |
| SPLIT SCREEN | due scene insieme (sopra e sotto in 9:16) | "lui… e intanto lei", prima e dopo | `SceneRender.split` con camA/camB / due `<Camera2D>` | swoosh di apertura |

## C. Effetti di IMMAGINE (post-processing, `fx.ts`)

| Effetto | Parametro | Quando | 2D (CSS) |
|---|---|---|---|
| MOTION BLUR / SPEED LINES | `dir`, `zoom` + linee SVG | velocità | `filter: blur` stirato + SVG |
| ABERRAZIONE CROMATICA | `ca` | impatto, glitch, energia | 3 copie RGB sfasate (mix-blend-mode) |
| SHOCKWAVE | `rip` (onda che si allarga) | esplosione, atterraggio, potere | cerchio che si allarga con distorsione (SVG displacement) |
| IMPACT FRAME | `inv = 1` per 1-2 fotogrammi + flash | il colpo più forte (stile anime) | `filter: invert(1)` |
| COLOR GRADING / LOOK | `sat`, `con`, `bri`, `tint` | ogni mondo e ogni emozione ha il suo colore (notte blu, ricordo caldo) | `filter: saturate() contrast() sepia()` |
| SEPPIA / FLASHBACK | `sepia`, `grain`, `flicker` | ricordo, "100 anni fa" | stesso con CSS |
| VHS | `vhs` | rewind, "registrazione", anni 90 | linee + aberrazione |
| GLITCH | `glitch` | errore, horror, teletrasporto, "il gioco si rompe" | fette spostate + RGB |
| VIGNETTA | `vig` | sempre leggera (0,15-0,25); forte per paura o ricordo | radial-gradient |
| IRIS OUT | `iris` (cerchio che si chiude su un punto) | finale da cartone, "fine" comica | `Overlays2D iris` |
| LETTERBOX | bande nere | momento "cinematografico", serio | `Overlays2D letterbox` |
| FLASH BIANCO | luminosità al massimo per 2 fotogrammi | stacco forte, esplosione, foto | `Overlays2D flash` |

## D. Effetti di ANIMAZIONE (personaggi e oggetti)

| Principio | Cosa fa | Quando |
|---|---|---|
| SQUASH & STRETCH | schiaccia all'impatto e si allunga in velocità (il volume resta uguale: x·y·z = 1) | palle, salti, atterraggi, facce buffe |
| ANTICIPATION | piccolo movimento contrario prima dell'azione (si piega prima di saltare) | ogni azione importante, altrimenti sembra robotica |
| FOLLOW-THROUGH / OVERSHOOT | dopo l'azione va un po' oltre e torna (`elastic`) | scritte che entrano, oggetti che si fermano, teste che girano |
| AFTERIMAGE / GHOST TRAIL | copie trasparenti dietro a chi corre | super velocità, scatti |
| SMEAR FRAME | 1-2 fotogrammi allungati nel movimento veloce | cartone, gag |
| PARTICELLE | esplosione, schegge, coriandoli, polvere, scintille | ogni impatto, ogni vittoria, ogni atterraggio |
| ESPRESSIONI | faccia che cambia sulla parola giusta (shocked, grin, suspicious…) | ogni reazione: la faccia è metà della storia |

## E. Testi e grafica (sopra al video, in HTML)

| Effetto | Cosa fa | Quando |
|---|---|---|
| KINETIC TYPOGRAPHY | parole grandi che entrano a tempo con la voce, con un contatore che sale | numeri, regole, l'aggancio ("1 € AL GIORNO") |
| STICKER / EMOJI POP | adesivo che entra con overshoot e rotazione | reazioni, gag, "WOW" |
| HUD / CONTATORE | barra, soldi, giorni, altezza… sempre visibile | survival, sfide (dà un motivo per restare) |
| NAME TAG / FREEZE CARD | nome e descrizione del personaggio | presentazioni |
| SOTTOTITOLI PAROLA PER PAROLA | la parola detta si illumina | sempre (nella zona 70-85%) |
| CLIFFHANGER CARD | scritta finale "PARTE 2?" | serie, finali aperti |

## F. Transizioni tra scene

- **Stacco secco**: è il default, il più usato.
- **Whip pan**: cambio di luogo veloce.
- **Match cut**: stessa forma o stesso movimento in due scene diverse, per esempio una palla che diventa la luna.
- **Zoom dentro** a una finestra o a un oggetto, e si esce nella scena dopo.
- **Flash bianco**: tempo che passa o esplosione.
- **Iris**: finale.
- **Glitch**: teletrasporto.
- Ogni transizione ha il suo suono: whoosh, riser, impatto.

## Come si chiede un effetto (per chi scrive i prompt)

Formula: **[EFFETTO] + [momento preciso] + [durata] + [suono]**. Per esempio: "freeze frame quando il barile esplode,
1,5 s, camera che gira attorno, scritta 'Questo sono io.', suono ding". Se non si indica niente, Claude li sceglie con
la mappa che trovi nella guida di regia (`regia.md`).
