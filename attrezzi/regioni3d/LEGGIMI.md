# Regioni in 3D che recitano

Le 20 regioni italiane come tessere di plastilina coi monti veri, occhi, palpebre, sopracciglia e bocca. Si staccano, scivolano, saltano, parlano.
Blender come modulo Python (`pip install bpy==5.3.1 pillow`, Python 3.13): gira nel cloud con la sola CPU, senza il PC di Gio.

## File
- `regioni3d.py` l'attrezzo. `scena()` luce e mare; `carica(rilievo)` le regioni; `vicini(countries.json)` i paesi attorno; `guarda(cam, None, punto, dist, inc, giro, scossa)` la camera.
  Ogni `Regione`: `muovi(dx, dy, z, rx, ry, rz, sc)`, `sguardo(x, y)`, `palpebre(0 sbarrate ... 1 chiuse)`, `sopracciglia(+ arrabbiato, - preoccupato, su)`, `bocca(0-1)`.
- `film/<nome>/film.py` un film = una funzione `stato(t)` che decide tutto al secondo t (niente chiavi: si può fare un fotogramma qualsiasi da solo).
- `film/<nome>/voci.py` voci Edge con i tempi delle parole e il volume (`amp.json`), che apre e chiude le bocche.
- `film/<nome>/prova.py` foglio di fotogrammi piccoli in circa 1 minuto: SEMPRE prima del render.
- `film/<nome>/monta.py` scritte, contatori, suoni, musica.

## Render
Scrivi `<film> <largo> <nome versione>` in `RENDER` e fai push su un ramo `claude/...`: 20 macchine di GitHub in parallelo, poi il grezzo arriva in `uscita/` nello stesso ramo.
360 = bozza, 900 o 1080 = buono. Togliere `uscita/` prima di unire il ramo.

## Trappole
- In `film.py` non usare per le variabili i nomi delle funzioni (`out`, `voce`, `back`).
- Le pupille devono stare sotto la palpebra (raggio 1,12): se no bucano la palpebra e si vede solo in grande.
- Oggetti sopra una regione (orologio, vulcano): spostarli dal viso, con `OCCHI` si spostano gli occhi.
- Le regioni piccole (Valle d'Aosta, Molise) hanno occhi piccoli: avvicinare la camera.
- Personaggi nostri: niente braccia nere, guanti e scarpe come quelli di ZynnClipps.
