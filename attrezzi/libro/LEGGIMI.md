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
