# "Chi si nasconde nel libro?" (canale bambini)
Grafica fumetto veloce in three.js, tutta nel cloud: un video di 25 secondi e' pronto in circa 4 minuti.
Serve una volta: `mkdir -p /tmp/lib && cd /tmp/lib && npm i three@0.170`; python con edge-tts, pyworld, pillow.
1. `storie/<nome>.json` = copione e voci, poi `VOCI=<cartella> python voci.py storie/<nome>.json`
2. `storie/<nome>.js` = tempi e scene; `animali.js` = animali (pezzi 3D schiacciati sulla pagina, poi vivi); `libro.js` = set; `motore.js` = contorni e colore a matita
3. `foglio.sh <nome> t,t,t` = prova (/tmp/libro.jpg, 6 secondi)
4. I suoni di ogni storia stanno in TEMPI.SUONI (esempio: storie/elefante.js); comune.js = pezzi uguali per tutte.
5. `VOCI=<cartella> fai.sh <nome> <uscita.mp4>` = video finito; `copertina.py <nome> <secondo> <uscita.jpg>`
Ogni storia cambia animale e quello che combina fuori dalla pagina: mai due video uguali.
