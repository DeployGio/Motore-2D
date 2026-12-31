# Regioni in 3D che recitano

Le 20 regioni italiane come tessere di plastilina coi monti veri, occhi, palpebre, sopracciglia e bocca. Si staccano, scivolano, saltano, parlano.
Blender come modulo Python (`pip install bpy==5.3.1 pillow`, Python 3.13): gira nel cloud con la sola CPU, senza il PC di Gio.

## File
- `regioni3d.py` l'attrezzo. `scena()` luce e mare; `carica(rilievo)` le regioni; `vicini(countries.json)` i paesi attorno; `guarda(cam, None, punto, dist, inc, giro, scossa)` la camera.
  Ogni `Regione`: `muovi(dx, dy, z, rx, ry, rz, sc)`, `sguardo(x, y)`, `palpebre(0 sbarrate ... 1 chiuse)`, `sopracciglia(+ arrabbiato, - preoccupato, su)`, `bocca(0-1)`.
- `film/<nome>/film.py` un film = una funzione `stato(t)` che decide tutto al secondo t (niente chiavi: si può fare un fotogramma qualsiasi da solo).
- `film/<nome>/voci.py` voci Edge con i tempi delle parole e il volume (`amp.json`), che apre e chiude le bocche.
- `film/<nome>/prova.py` foglio di fotogrammi piccoli in circa 1 minuto: SEMPRE prima del render.
- `film/<nome>/monta.py` scritte, contatori, suoni, musica: `VOCI=<cartella dei v_*.wav> python monta.py <grezzo.mp4> <pos.json> <uscita.mp4>`. Le voci si rifanno con `voci.py`.
- `film/<nome>/copertina.py` copertina: due facce e 2-4 parole enormi, fra y 230 e 1560.

## Render
Scrivi `<film> <largo> <nome versione>` in `RENDER` e fai push su un ramo `claude/...`: 40 pezzi, 20 macchine di GitHub alla volta (se una si pianta riparte da sola), poi il grezzo arriva **nascosto** nella release in bozza `anteprime-nascoste` di Mappamondo, come `grezzo-<film>-<nome>.mp4` e `.json`.
Per prenderlo: `gh api "repos/DeployGio/Mappamondo/releases?per_page=100"`, trovare l'id del file negli `assets`, poi `gh api -H "Accept: application/octet-stream" repos/DeployGio/Mappamondo/releases/assets/<id> > grezzo.mp4`. Questo repo è pubblico: niente mp4 qui, neanche nei rami (Gio 31/12).
Un quarto numero nella riga rifà solo da quel fotogramma in poi (`sicilia-ponte 900 v2 1275`); poi si incolla al video vecchio con ffmpeg.
360 = bozza, 900 o 1080 = buono.

## Trappole
- In `film.py` non usare per le variabili i nomi delle funzioni (`out`, `voce`, `back`).
- Pupille e luce sono calotte della stessa sfera del bianco: non usare palline schiacciate, che ruotando entrano nell'occhio.
- Fumo e schiuma: guardarli in fila di fotogrammi, coprono facilmente gli occhi di chi sta dietro.
- Il primo fotogramma ha già occhi aperti e azione; i numeri dei contatori sono gli stessi che dice la voce in quel momento.
- Oggetti sopra una regione (orologio, vulcano): spostarli dal viso, con `OCCHI` si spostano gli occhi.
- Le regioni piccole (Valle d'Aosta, Molise) hanno occhi piccoli: avvicinare la camera.
- Personaggi nostri: niente braccia nere, guanti e scarpe come quelli di ZynnClipps.
- La fine è il punto dove si molla: niente facce ferme per più di 2 secondi, anche di notte qualcuno si muove o apre un occhio.
- 40 pezzi a 900 = circa un'ora. Un pezzo che resta fermo da solo per più di 25 minuti: annullare e rilanciare solo i falliti (`rerun-failed-jobs`), gli altri restano.
