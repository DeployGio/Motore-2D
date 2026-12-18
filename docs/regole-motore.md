# Regole del motore: si aggiunge, non si cambia

Gio 18/12: il motore è una cassetta degli attrezzi che cresce. Chiunque lo usa (le discussioni dei canali,
le sessioni notturne) può migliorarlo, ma **solo aggiungendo capacità**. Quello che c'è già non si cambia.

## Cosa si può fare

- Aggiungere un attrezzo nuovo: un'animazione, una scena, uno sticker 2D, un effetto, un tipo di copertina, una voce.
- Ogni attrezzo nuovo ha un **interruttore**: un campo nuovo nel copione o nel `config.yaml` del canale.
  Spento di default. Lo accende solo il canale che lo vuole.
- Nuovi file (componenti in `video/src/`, moduli in `clipping/`) invece di riscrivere quelli esistenti.

## Cosa non si fa

- Non cambiare come funziona un attrezzo che c'è già (globo, mappe, omini, voce, sottotitoli, audio, copertine).
- Non cambiare valori di default, tempi, colori, ritmo della voce per tutti.
- Se un attrezzo esistente si può fare meglio: si aggiunge una **variante nuova** con il suo interruttore,
  e Gio decide se e dove accenderla.
- Il codice nuovo di montaggio non va nei repo dei canali (clipping, Mappamondo...): va qui, così resta per tutti.
  Nei repo dei canali restano regole, copioni, config e dati.

## Come si prova prima di unire

1. Lavoro su un ramo, mai direttamente su `main`, e PR verso `main`.
2. Lanciare **Monta i video** con `prova: true` sul ramo, per **ogni** canale di `canali.json`.
3. I video di prova dei canali che non accendono l'attrezzo nuovo devono restare uguali a prima
   (stessa durata, stesse scene). Scriverlo nella PR con i link alle anteprime `motore-prova-*`.
4. Gio unisce la PR.
