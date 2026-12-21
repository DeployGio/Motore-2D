---
name: regia-video
description: Regia di video brevi verticali (Shorts/TikTok/Reels) in 2D o 3D. Sceglie inquadrature, movimenti di camera, effetti (freeze frame, crash zoom, slow motion...), ritmo dei tagli e suoni degli effetti. Usala quando si crea o si migliora la regia/animazione di un video, anche se nessuno nomina gli effetti.
---

# Regia video (inquadrature, effetti, ritmo)

Questa skill fa una cosa sola: la **regia**, cioè dove sta la camera, come si muove, quando si taglia, quali effetti
e con quale suono. Rende i video più professionali senza cambiare l'idea del canale.

## Limiti (da rispettare sempre)

1. **Le regole del canale vincono.** Prima di tutto si legge `CLAUDE.md`, la memoria e le regole del repo. Se dicono altro (stile, musica, durata, numero di effetti, dove salvare), si segue il canale.
2. **Si tocca solo la regia**: camera, inquadrature, transizioni, effetti visivi, testi animati, suoni degli effetti, ritmo dei tagli. **Non si cambiano** storia, copione, voci, personaggi, modelli 3D, musica, titoli, pubblicazione, workflow o impostazioni.
3. **Si adatta all'idea.** Non tutti i video vogliono effetti. Un video calmo (mappe, spiegazioni, curiosità) usa soprattutto movimenti di camera morbidi e testi animati. Un video d'azione usa di più. Il livello si sceglie con la tabella "Intensità" in `reference/regia.md`. Nel dubbio: meno effetti, ma giusti.
4. **Nessuna iniziativa fuori dal compito.** Niente nuovi video, nuove regole, nuovi file di configurazione, nuove skill o memorie: si fa solo quello che è stato chiesto. Se la persona sta solo parlando o chiedendo, si risponde e basta.
5. **Indicazioni esplicite della persona prima di tutto.** "Qui niente effetti", "usa il freeze frame quando…", "solo inquadrature": si fa esattamente così.
6. **Si usa lo strumento del progetto.** Il codice in `code/` è un aiuto: si copia o si adatta solo se il progetto usa Three.js o Remotion. Altrimenti si applicano le stesse regole con gli strumenti del progetto (editor, ffmpeg, After Effects, Canva, ecc.).

## Come si usa

1. Si leggono le regole del canale e il copione. Si sceglie l'intensità (1 calma, 2 storia, 3 azione) in `reference/regia.md` §1.
2. Si leggono le guide che servono:
   - `reference/inquadrature.md`: piani, angoli, dialoghi, fov, regole del 9:16, controllo finale. Foto di esempio in `esempi/inquadrature/`.
   - `reference/effetti.md`: tutti gli effetti (tempo, camera, immagine, animazione, testi, transizioni) con il 3D, il 2D e il suono.
   - `reference/regia.md`: struttura dello Short, mappa momento → effetto, ritmo, audio, procedura e checklist.
3. Si scrive la shot list. Per ogni momento:
   - tempo;
   - piano e angolo;
   - movimento;
   - effetto (se serve);
   - suono.

   Gli stacchi vanno legati alle parole (tempi del TTS) o alle azioni.
4. Si realizza. In un progetto Three.js:
   - `code/three/camera.ts`: `frame`, `clearShot`, `twoShot`, `overShoulder`, `pov`, `push`, `orbit`, `crane`, `dollyZoom`, `crashZoom`, `shake`;
   - `code/three/fx.ts`: post-processing con motion blur, aberrazione, shockwave, grading, VHS, glitch, iride e split screen;
   - `code/three/timewarp.ts`: freeze, slow motion, speed ramp, hit stop, rewind.

   In 2D con Remotion si usa `code/remotion-2d/Camera2D.tsx`.
5. Si controlla prima del render: foglio di foto 1/s, soggetto mai coperto, camera mai dentro i muri, zone sicure per titolo e sottotitoli (`reference/inquadrature.md` §9).
6. Alla fine si scrive in 3 righe cosa si è usato e dove (secondi), così la persona controlla.

## Esempi

- `code/esempi/Inquadrature.tsx`: catalogo di 27 inquadrature fatte con il kit (le foto in `esempi/inquadrature/`).
- Repo blox-serie, `progetti/serie/src/vetrina/`: video "vetrina" con 24 effetti (regia, tempo del mondo, props, suoni).
