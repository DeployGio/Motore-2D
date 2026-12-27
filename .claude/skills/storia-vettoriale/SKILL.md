---
name: storia-vettoriale
description: Fa i video di Story Channel sulla BASE del 26/12 (personaggi originali in mondi 3D, regia, transizioni, aure, suoni); il file prompt-video.md accanto contiene regole e LISTA DI CONTROLLO obbligatoria. Usala per OGNI video o prova di Story Channel, prima di cominciare e prima di consegnare.
---

> **Nel Motore 2D (Gio 27/12)**: skill copiata dal Motore 3D come attrezzo IN PIÙ. Si prende solo se serve
> (disegni vettoriali, personaggi, regia, effetti). Le regole di Story Channel scritte qui valgono solo per quel canale,
> non per gli altri. I percorsi di codice citati (`progetti/vettoriale/`, `src/`, `scripts/`) sono nel repo Motore-3D.


# Storia vettoriale (grafica nuova di Story Channel)

**PRIMA DI TUTTO**: leggi `prompt-video.md` in questa cartella (copia di `regole/prompt-video.md` del repo canale). Contiene le regole, la qualità minima e la LISTA DI CONTROLLO, che si spunta voce per voce prima di consegnare. Se qualcosa qui sotto dice il contrario, vince il prompt.

Personaggi, mondi e storie sono originali, inventati per il canale. Questa skill dice solo COME si fa la grafica.
I video vecchi in `progetti/vettoriale/` servono solo per il codice e gli attrezzi, non per personaggi o storie.
Codice di esempio completo: `progetti/vettoriale/` (base + un esempio di 84 s con 55 scene).

## Regole di Gio (25/12)
- Durata massima 1:20-1:30, con tante scene (una ogni 1-2 secondi, legata alle parole).
- Format del canale e presentazione del SOLO protagonista restano.
- Mondo a 360 gradi: la camera deve poter girare e volare (drone) e vedere sempre qualcosa.
- Tutto animato nei dettagli, fluido. Effetti visivi E sonori su ogni azione.
- Copione a frasi corte e accattivanti. Colori meno "cartone": ombre, sfumature, atmosfera (neve, pioggia, braci).
- Prove senza musica di sottofondo, salvo richiesta. Mai pubblicare senza il sì di Gio.

## Metodo
1. **Copione e voce**: `scripts/tts_pilota.py` (righe `SC|nome` e `R|testo`), esce il json con i tempi di ogni parola. Ogni scena parte su una parola.
2. **Disegni** (`personaggi.js`): SVG scritti a mano su tela 800x1200, piedi a y 1160. Testa circa 1.16, contorno spesso caldo `#2a1418`, ombra netta "cel" con clipPath (`cel()`), riflessi lucidi su capelli e occhi, arti corti e spessi con gomito e ginocchio (`arto`). Espressioni con `faccia(tipo)`. Ogni figura ha `uid` diverso se sta nello stesso SVG.
3. **Mondi** (`motore.js`, `MONDI`): terreno e cielo con texture, oggetti come carte e scatole, e un ANELLO di carte tutto intorno (`anello`) così ogni direzione ha uno sfondo.
4. **Scene** (`s1.js`, `s2.js`): `shot(t0, mondo, fn)`. In `fn` si muove la camera (`c.look`, `c.orbita`), si mettono i personaggi (`c.f(nome, posa, x, y, z, altezza)`), e si riempiono gli strati `c.mid` (raggi, aloni, titoli dietro al personaggio) e `c.ov` (linee di velocità, impatto bianco, particelle). `c.blur` = sfocatura dello sfondo, `c.grade` = colore della scena.
5. **Resa** (`render.js`): due passate 3D (mondo sfocato + personaggi nitidi sul layer 1), bloom con filtro SVG, sfocatura di 0.05 s a ogni stacco, schiaccia-e-allunga all'entrata, ombre lunghe = copie piatte stese a terra, sottotitoli fuori dal filtro.
6. **Controllo**: `node render.js foto:0-54 st/a` fa 3 foto per scena, `foglio.py` le mette in un foglio. Si correggono inquadrature e disegni PRIMA del render.
7. **Render**: 4 processi insieme `node render.js range:f0-f1 fr/f f0` (circa 25-30 minuti per 85 s nel cloud). Poi ffmpeg: fotogrammi 30 fps + voce + `sfx.py`.

## Mondo in 3D vero (Gio 25/12 20:47: il bello del canale è il miscuglio 2D + 3D)
- Personaggi = disegni 2D. Mondo e oggetti = volumi 3D veri (`m3.js`, `O3`): materiale a toni + contorno scuro (`pz`), luci per mondo (`luci`). Mai mondi fatti solo di cartoncini.
- Oggetti che il personaggio usa (frutto, forziere, barca) in 3D con `c.prop(nome, O3.x)`: stanno nitidi sul layer dei personaggi.
- Atmosfera SEMPRE, dietro e davanti ai personaggi (`ATMO` per mondo: raggi, polvere, foglie, braci, pioggia, foschia).
- Camere varie: dal basso, dall'alto, drone, giri; i personaggi respirano anche da fermi (default in `c.f`).

## Regole di Gio del 25/12 sera (versione 3)
- Proporzioni dei personaggi = quelle di prima del canale (testa 1.16, non chibi 1.45), con la qualità dei disegni nuovi.
- Dettagli 2D disegnati SOPRA il 3D (`m4.js`): trame disegnate (`T2`: mattoni, tegole, pietre, chiome) e decalcomanie (`dec`, `prato`: finestre, porte, edera, ciuffi, fiori, manifesti, crepe, schiuma, lanterne).
- Mosse del personaggio curate come nel vecchio stile: preparazione, scia, impatto, nemico che vola.
- Personaggi vivi: occhi che sbattono, capelli/cappello che seguono, luce del mondo (`LUCE`: tinta + bordo di luce).
- Suoni: libreria `suoni/` o creati da noi; la mossa del personaggio ha un suono suo.

## Trappole viste
- Video verticale = campo stretto: soggetti entro mezzo metro dal punto guardato quando la camera è a 3 m.
- Scritte grandi: massimo font 215 su 1080 di larghezza, sennò escono dallo schermo.
- Fumetti e scritte mai sulla faccia; sottotitoli a 3/4 dello schermo: non mettere il nome lì.
- Personaggi in acqua: tagliarli con clipPath alla linea dell'acqua (`sott`).
- Mai piedi sotto il pavimento. Personaggi sdraiati: controllare che restino in campo.
- Suoni: voce a -18 dB medi, effetti a circa -30 dB medi.

- Mai scrivere lo stesso mp4 in project-files con due ffmpeg insieme: montare in /tmp e copiare alla fine.
- Vela o albero della barca davanti al personaggio lo coprono: metterli dietro rispetto alla camera.

## Attrezzi della base (dove sono)
- `Carta` (`progetti/serie/src/personaggi/carta.ts`) + `vecchi.js`: personaggi come pezzi 3D illuminati. Per un personaggio nuovo: `cast.ts` suo, disegni suoi in carta.ts, nome in `VNOMI`, espressioni in `VMOOD`.
- Regia (`orso/o4.js`): `inq` (camera che calcola la distanza), `scena` (un'azione filmata da più punti), `popK`.
- Mondi: `mod()` con modelli CC0, `curaC`, `dett2`, `atmoP`, `ATMO`. Effetti: `auraP`, `onda3`, `detriti3`, `lottaV`, `recita`, `shP`. Transizioni: `copK`, `TRX`.
- Voce RV, 4 processi di render uno ogni 6 secondi, `foglio.py` per i fogli di controllo.
