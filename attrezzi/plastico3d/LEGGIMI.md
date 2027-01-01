# Plastico 3D dell'Italia e ritagli 3D (1/1/2027)

Immagini fatte con Blender (`pip install bpy scipy pillow`, tutto nel cloud, nessun PC) e poi animate nei video su misura come fondali e ritagli:
aspetto 3D vero, ma il video si monta veloce come un 2D. Primo video: `prove/20270101-auto-in-autostrada.tsx`.

1. `python3 mappa.py giorno full,1.5,-3,112,200,10,30,20 hi,1.5,-3,112,126,28,30,22` (e `notte ...`): rilievo vero, Italia alzata, neve, alberi, città.
   Ogni lavoro = nome, centro x, centro y, larghezza, altezza (unità = 10 km), pixel per unità, inclinazione in gradi, campioni. `hi` dura 4 minuti, `full` 40 s.
   Prova prima con 8 px per unità e 8 campioni (8 secondi). Inquadratura di una zona: `ao,-41.2,45.2,15,26.67,72,62,32` (Valle d'Aosta).
2. `python3 strade.py`: `strade.json` con A1, A4, A14, A2, Sicilia, altre autostrade, strade statali, Sardegna e 900 punti di pioggia, già nelle
   coordinate dell'immagine (inclinazione 30). Dati: Natural Earth 10m roads (dominio pubblico).
3. `python3 sprite.py mini,medie,cab,uno,pers,casello 1 24`: ritagli trasparenti. `mini` = auto in 24 direzioni (per la mappa), `medie` = 3 modelli x 8 colori
   fronte e retro, `cab`/`uno` = cabrio con due persone (e il cane), `pers` = 4 persone, neonato, 2 pecore, cane, albero, `casello`. Per un oggetto nuovo:
   una funzione con `box`, `sfera`, `cil`, `prisma`. Prova con scala 0.45 e 10 campioni (20 secondi in tutto).
4. I file pronti stanno in `video/public/auto3d/` (i png salvati in webp qualità 92).

Trappole: i ritagli e il fondale devono avere la STESSA inclinazione (mappa 30, primi piani 50) e la stessa luce; il centro di ogni cella guarda z = 0,8.
