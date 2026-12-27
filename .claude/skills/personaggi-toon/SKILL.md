---
name: personaggi-toon
description: Fa video "racconto di un personaggio" in stile toon che sembra 2D ma è 3D (teste grandi ovali, facce disegnate, contorno nero, una parola alla volta). Usala per i video di Story blox Channel su personaggi di film, Marvel e anime (es. "Perché è orribile essere Paul Atreides").
---

> **Nel Motore 2D (Gio 27/12)**: skill copiata dal Motore 3D come attrezzo IN PIÙ. Si prende solo se serve
> (disegni vettoriali, personaggi, regia, effetti). Le regole di Story Channel scritte qui valgono solo per quel canale,
> non per gli altri. I percorsi di codice citati (`progetti/vettoriale/`, `src/`, `scripts/`) sono nel repo Motore-3D.


# Personaggi toon: racconto di un personaggio

Riferimento di Gio (21/12): i video di OraSentiQua ("Perché è orribile essere ...", "10 cose strane su ...").
Lo stile si copia, i personaggi e le storie sono nostri: temi Marvel, anime, film e serie.

## Come deve uscire (lo stile)
- **Sembra 2D, è 3D.** Colori a 3 toni piatti (`MeshToonMaterial`), contorno nero spesso (inverted hull), niente PBR, niente riflessi.
- **Personaggi**: testa grande a uovo (guance larghe, mento più stretto), corpo piccolo, mani semplici.
  La faccia è **disegnata** su tela: occhi grandi a mandorla con palpebra spessa, sopracciglia marcate, naso a linea, bocca piccola.
  Le emozioni si vedono da lontano: lacrime che scendono, guance rosse, sopracciglia inclinate.
- **Riconoscibili dal dettaglio-firma**, non dalla faccia vera: capelli, vestito, colore degli occhi, un oggetto
  (Paul = capelli mossi scuri, tuta del deserto; occhi blu quando "cambia"). Niente loghi, niente foto, niente frame dei film.
- **Inquadrature**: tanti primi piani. La testa sta nella metà alta del 9:16, la parola del sottotitolo sotto il mento.
  Campi larghi solo per i luoghi (deserto, castello) e per i momenti grandi (folla, mostro).
- **Sottotitolo**: UNA parola alla volta, grande (≈104 px), bianca con bordo nero spesso, al centro (top ≈1150), piccolo "pop".
- **Luce**: neutra sulla pelle (niente pelle arancione). Il colore forte va nel cielo e nell'ambiente (tramonto, notte blu, rosso delle visioni, fuoco).
- **Ritmo**: un'inquadratura per frase, stacco con "swoosh". Camera sempre un po' viva (spinta lenta, leggero mano libera); scossone solo nei colpi.

## Il format "Perché è orribile essere X" (~50-60 s)
1. **Gancio** (2 s): primo piano del personaggio che piange + titolo detto dalla voce.
2. **Infanzia/origine**: perché è partito male.
3. **3-5 colpi** in crescendo, ognuno con un'immagine chiara (oggetto, luogo, persona). Dettagli concreti, non riassunti.
4. **Momento felice** breve, che poi viene tolto.
5. **Colpo finale**: diventa quello che temeva / perde tutto.
6. **Chiusura**: aggancio all'attualità (film nuovo, stagione nuova) + "Che personaggio vuoi dopo? Scrivilo nei commenti."
Frasi corte, parlate, presente storico. Niente spoiler pesanti del film appena uscito: solo aggancio.

## Attrezzi (progetti/serie/src/personaggi)
- `toon.ts`: `Toon(spec)` = personaggio. `setFace({mood, tears, lookX, lookY, blink})` con mood
  `neutro | triste | piange | paura | rabbia | deciso | sorriso | dolore | chiusi | vuoto`. Pose: `rest, breathe, walk, handsFace, reach, fist, raise`.
  Spec: pelle, capelli (`mosso | corto | rasato | lunghi | treccine | raccolti | calvo | velo`), vestito (`uniforme | tuta | felpa | tunica | mantello`), `hood`, `kid`, `height`, faccia (`beard, stubble, freckles, lashes, blueEyes`).
- `sets.ts`: `skyDome`, `lights`, `Deserto(night)`, `Verme` (`pose(k, base, verso, altezza)`), `Castello`, `Prova` (stanza buia, scatola, ago). Set nuovi = classi nuove qui, riusabili.
- `dune/Paul01.tsx`: esempio completo. Ogni frase ha il suo blocco; `C(...)` = camera da A a B; `CU(personaggio, ...)` = primo piano già impaginato giusto (testa in alto, sottotitolo libero).
- `ProvaToon.tsx`: foto di prova dei personaggi (composizione `ProvaToon`).

## Procedura
1. Copione in `story/<nome>.txt` (righe `SC|scena` e `R|frase`). Parole difficili in `scripts/pronuncia.json` (es. Atreides → Atrèides, Chani → Ciàni).
2. Voce: `PAUSA=0.16 python3 -I scripts/tts_pilota.py story/<nome>.txt public/<nome>/voice.wav src/personaggi/<film>/<nome>.json`
   (narratore `R` = Diego +22% −32 Hz: tono ≈140 Hz e ritmo misurati sui video di riferimento. Nel cloud serve `EDGE_CA=/root/.ccr/ca-bundle.crt`).
3. Personaggi in `src/personaggi/<film>/cast.ts`, regia in `<Nome>.tsx`, composizione in `src/Root.tsx`.
4. Audio: `python3 -I scripts/sfx_<nome>.py ...` (musica originale da `musica.py`, stili `triste` ed `epico`; effetti sintetizzati; la musica si abbassa sotto la voce).
5. **Controllo prima del render**: foglio di foto 1 al secondo (`COMP=<Nome> node stills.mjs /tmp/x 15,45,... 0.2`). Guardare che:
   faccia mai coperta dal sottotitolo, camera mai dentro teste/oggetti, nessuno tagliato in alto, pelle non arancione, l'oggetto della frase si vede.
6. Render sul PC di Gio: workflow `render.yml` con `dove=pc`, `composizione=<Nome>`, `nome=<nome>`. Per vederlo da qui: `condividi.yml` (release "anteprime").
7. La pubblicazione NON si fa da qui: il video va a Gio, pubblica lui (repo del canale `blocs-series`).

## Aggiornamento 22/12: stile "carta" 2D dentro il mondo 3D (quello giusto, Gio)
Il toon 3D (Paul01) è stato bocciato. Si usa `src/personaggi/carta.ts` (personaggi disegnati a pezzi su piani, teste grandi
×1.28, sempre girati verso la camera) dentro i luoghi 3D di `citta3d.ts` (Vicolo, Redazione, Casa, Laboratorio, CittaNotte)
con `palco.ts` (sfocatura leggera, k 0.3-0.5: nei riferimenti lo sfondo si legge bene). Esempio completo: `venom/Venom01.tsx`.

Regia (skill `regia-video`, intensità 2, adattata ai video OraSentiQua di riferimento):
- stacchi SECCHI ogni 1,5-2,5 s sulle parole (lista `CUTS` legata ai tempi del json), niente transizioni vistose;
- ogni inquadratura ha un push lento (8-12%), piani MS/MCU/CU quasi frontali, inquadrature con `frame()` del kit
  (`src/regia/camera.ts`), coppie con il soggetto "coppia" `M(a,b)` (il `twoShot` del kit esce troppo largo per noi);
- sfondi PIENI e vicini (muro di mattoni, redazione con schermo, casa), mai cielo nero vuoto dietro le teste;
- trucchi dei riferimenti: foglietti che spuntano accanto alla testa ("LICENZIATO", "SFRATTO"), ombra sul muro (la sagoma di
  chi non c'è), inserti di oggetti (la vasca del simbionte), personaggio di spalle che se ne va;
- un solo effetto forte per svolta (flash quando succede la cosa, crash zoom sulla parola shock), suono sincronizzato
  (`scripts/sfx_venom01.py`: fruscio leggero solo dove cambia luogo, pop, battito, ringhio, boom).
- Controllo: una foto per inquadratura (70% della durata) prima del render; trappole viste: inserto troppo vicino a una
  sfera (cerchio che riempie lo schermo), camera dietro il divano nella Casa, personaggio dietro un altro.

## Regole fisse di Gio (22/12, video Itachi): valgono per OGNI video del canale
Esempio completo: `itachi/Itachi01.tsx` + `itachi/luoghi.ts` + `scripts/sfx_itachi01.py` + `scripts/musica_giappone.py`.
Livello minimo: Venom v4. Ogni video nuovo deve essere almeno così e migliorare qualcosa.
- **Frase d'apertura sempre diversa**: non sempre "Perché è orribile essere X". Va bene un sinonimo o una frase nuova
  (es. "Nessuno ha sofferto quanto Itachi Uchiha."). Registro delle aperture usate nel repo del canale.
- **Un mondo, quello del personaggio**: il luogo deve SEMBRARE il mondo del personaggio, con gli oggetti che si riconoscono subito
  (Naruto: portone verde di Konoha, roccia degli Hokage, torre rossa col 火, ramen, stendardi con la Foglia, alberi giganti, ventagli Uchiha).
  Niente oggetti generici fuori posto (lampioni, strisce pedonali), niente personaggi di altri mondi, nemmeno nelle foto di prova.
- **Ambientazioni dettagliate, fatte con calma**: cielo a sfera (`cielo`), montagne lontane, file di case dietro, alberi,
  pavimenti con texture, oggetti tipici, luci calde/fredde. Mai sfondo nero vuoto. Helper in `itachi/luoghi.ts`.
- **Personaggi**: slanciati (`Spec2.slim`), senza collo, dettagliati e riconoscibili; ognuno diverso.
- **Grafica lucida**: `new Palco(gl, scene, camera, 1080, 1920, true)` (bagliori morbidi + colori più vivi) e `c.lucida()` su tutto il cast.
- **Luce da cinema per scena**: raggi, bagliori, braci, lampi, grana, color seppia per i ricordi, flash bianchi al massimo al 45%.
- **Entrata in diagonale** a ogni stacco, ma LEGGERA (x 0,07, y 0,03, rotazione 0,05, si smorza in ~0,3 s).
- **Camera**: ogni stacco parte più largo o più stretto e scivola al piano finale; in circa 4 stacchi su 10 (a caso) la camera
  GIRA piano attorno ai personaggi (direzione e ampiezza a caso), che restano rivolti alla camera.
- **Skill regia-video sempre**: ralenti nei momenti forti (`SLOW` + `slowU`: il mondo rallenta, la camera no, vignetta e soffio
  sonoro), prospettive (effetto vertigine/dolly zoom sullo shock, grandangolo dal basso per il personaggio potente,
  grandangolo vicino per i poteri). Ogni frase mostrata con un'azione.
- **Voce**: narratore `R`, pronuncia chiara (nomi stranieri accentati in `scripts/pronuncia.json`, es. Uchiha → Ucìha),
  tono un filo preoccupato ma non esagerato: dopo il TTS `ffmpeg -af "vibrato=f=5.5:d=0.035,acompressor=threshold=-20dB:ratio=2"`.
- **Musica originale nello stile del mondo** (niente brani con copyright): Naruto = koto, shakuhachi, taiko (`musica_giappone.py`);
  sezioni che seguono il racconto, silenzio prima dei colpi forti.
- **Effetti sonori** dalla libreria `suoni/` (skill `suoni-video`) + suoni a tema fatti col codice; voce sempre sopra; mix −14 LUFS.
- **Controllo**: foglio di tutte le inquadrature (inizio e fine) prima del render, poi foglio 1/s del video finito.
- Si pubblica solo col sì di Gio (repo del canale `blocs-series`, cartella `da-caricare/`).
- **Apertura d'azione**: il primo stacco anticipa la scena più forte del video (flash-forward al ralenti), oppure ripete una
  scena del video o un flashback, come funziona meglio; poi stacco con flash sul titolo/nome. In Itachi01: `switch (i === 0 ? 23 : i)`.
