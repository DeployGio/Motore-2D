# "Chi si nasconde nel libro?" (canale bambini)
Grafica fumetto veloce in three.js, tutta nel cloud: un video di 25 secondi e' pronto in circa 4 minuti.
Serve una volta: `mkdir -p /tmp/lib && cd /tmp/lib && npm i three@0.170`; python con edge-tts, pyworld, pillow.
1. `storie/<nome>.json` = copione e voci, poi `VOCI=<cartella> python voci.py storie/<nome>.json`
2. `storie/<nome>.js` = tempi e scene; `animali.js` = animali (pezzi 3D schiacciati sulla pagina, poi vivi); `libro.js` = set; `motore.js` = contorni e colore a matita
3. `foglio.sh <nome> t,t,t` = prova (/tmp/libro.jpg, 6 secondi)
4. I suoni di ogni storia stanno in TEMPI.SUONI (esempio: storie/elefante.js); comune.js = pezzi uguali per tutte.
5. `VOCI=<cartella> fai.sh <nome> <uscita.mp4>` = video finito; `copertina.py <nome> <secondo> <uscita.jpg>`
Ogni storia cambia animale e quello che combina fuori dalla pagina: mai due video uguali.

## Mondo in 3D (nascondino)
`prato.js` (prato, colline, siepi, orto, case, onda che colora il mondo) + `Bimbo` e `Coniglio` in `animali.js`; esempio completo `storie/nascondino.js`. Stessi comandi e stessi tempi (circa 7 minuti per 40 s).

## Voci naturali (Gio 1/1: "voci meno robotiche"), da usare SEMPRE al posto di voci.py
Qwen3-TTS (Apache 2.0, gira su CPU, circa 6 s per ogni secondo di voce). I campioni fissi dei personaggi sono in `voci-rif/` (N racconta, NI Nina, TI Tito, B animaletto), le descrizioni in `voci-personaggi.json`; `provini.py` inventa voci nuove.
- Ambiente: `uv venv -p python3.12 v && uv pip install --python v/bin/python qwen-tts soundfile`; modello `Qwen/Qwen3-TTS-12Hz-1.7B-Base` scaricato con curl da huggingface.co (4,3 GB, meno di 1 minuto).
- `naturali.py registra` in 2 processi, 2 prese a frase (circa 3 minuti), poi `naturali.py scegli` (rilegge ogni presa, tiene la piu' chiara, scrive i tempi delle parole). Rifare solo le frasi capite male: `registra ... 0 1 3 r1`. Cancellare una presa per usarne un'altra.
- "Uno... due... tre!" nel 4° campo del copione per far contare piano. Descrizioni "excited, high, bright" danno bambini striduli (oltre 500 Hz): meglio "natural conversational, not shrill".

## Canzoni in orizzontale (video lungo, Gio 1/1)
Esempio: `storie/canzone.js` (2:23, 22 scene, 120 battiti). Ogni scena e' indipendente e finisce in un file suo: se Gio ne boccia una si rifa' solo quella.
1. Parole e tempi: faster-whisper large-v3 (Systran, da huggingface.co) a pezzi di 25-40 s con `word_timestamps`; correggere a mano e salvare `storie/<nome>-parole.json` (righe di [secondo, parola]). Ritmo: flusso spettrale, qui battito ogni 0,5 s esatti.
2. Scene in `storie/<nome>.js` con `sc(nome, da, a, fn)`; `balla(personaggio, t, mossa)` con mosse molle, mani, lato, giro, batti, pugno. Luoghi in `luoghi.js` (foglio, cameretta, festa, astuccio), Leone in `animali.js`.
3. Prove: `foglio16.sh <nome> t,t,t`; tavola da mandare a Gio: `tavola.py`.
4. `scene.sh <nome> <cartella> [scene]` (25 minuti per 2:23), poi `monta_canzone.py` (1 minuto e mezzo). Copertina mezza bianca e mezza colorata: `BIANCO=1` + `copertina_canzone.py`.

### Canzone che conta (`storie/conta.js`, 1/1/2027)
- Pezzi nuovi riusabili: `ballo.js` (balli a tempo, salto, inchino: `inizia({TUT,WT,B})` con i battiti della canzone), `Numero(1..10)` vivi che si colorano e `Cane` in `animali.js`, `palco`, `arco`, `tappetone`, `baule`, `cappello`, `cieloacq`, `stella` in `luoghi.js`.
- Ogni canzone ha `storie/<nome>-parole.json` e `storie/<nome>-montaggio.json` (colore delle parole, effetti, volume: circa -14 LUFS).
- Copertina: `BIANCO=1` bianca, `BIANCO=2` a colori, `TAGLIO=.515` sposta la riga in mezzo.
- TRAPPOLA: un pezzo lungo che passa dietro la camera (assi del pavimento) lascia righe nere sopra i personaggi nei primi piani: farlo a pezzi da 1.

## Grafica "Morbida" (Gira il colore versione 2, 2/1/2027)
Pupazzi pelosi 3D morbidi: bianco = disegno a linea nera, colorato = vero, il pelo cresce.
- `morbido.js` motore (luci, zone di colore `zona().k`, pelo, arti di gomma), `pupi.js` personaggi (bimba, bimbo, `animale(s,tipo)`: leone coniglio panda volpe rana elefante topo, `pastello`) con un'ossatura sola e i balli `balla(q,t,B,mossa)`, `mondi.js` luoghi (soffitta, libro/savana, camera, giardino).
- `storie/canzone2.js`: una funzione per scena. `piatto(q,0..1)` = disegno sul foglio che si gonfia.
- Render: `./blocchi.sh canzone2 <cartella>` (circa 40 minuti, 4 processi; se la macchina si riavvia si rilancia e riparte). Una scena: terzo argomento `09-ruggito,...`.
- Poi `monta_canzone.py canzone2 <mp3> <cartella> <uscita>`. Copertina: fotogramma 201 + `copertina2.py <img> <uscita> "GIRA IL" "COLORE!"`.
- Lezioni: coniglio non oltre scala 1 (orecchie fuori quadro), salti sotto .95, in gruppo bimbi davanti al centro ed elefante grande dietro, pelo nascosto quando e' disegno (altrimenti scarabocchi neri).

## "Arancino" (terza canzone, 2/1/2027)
- `storie/arancino.js` (36 scene, 2:47), luoghi in `mondi2.js` (citta', piazza, ovile, alto, festa), macchina viva `auto()` e cane, gatto, tartaruga, pecora in `pupi.js`, effetti comuni in `effetti.js`.
- Short verticale: `storie/arancino-corto.js` + scene sotto `if(VERT)` in arancino.js (non si ritaglia l'orizzontale: tutti messi in profondita', parole in alto). `ORIZ= ./blocchi.sh arancino-corto <cartella>`, poi `monta_canzone.py arancino-corto <mp3> ...` (INIZIO nei tempi = da che secondo della canzone), copertina `copertina_corto.py`.
- Lezioni: la macchina va girata verso la camera (g = DX-.5 o piu'), di lato non si vede la faccia. Porte, semaforo e saracinesca vanno rimessi a posto in `luogo()` a ogni fotogramma, se no scattano fra un blocco e l'altro. Chi sta sulla strada della macchina va spostato prima.
