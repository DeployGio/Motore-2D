# Giro di miglioramento (Gio 18/12)

Gio: "migliorare i video in automatico, sia l'idea di ogni canale sia gli attrezzi del motore, regolarmente ma non
dopo ogni video", e "guardare i video degli altri con cose simili e prendere o migliorare quello che fanno loro e io no,
senza cambiare troppo l'idea".

## Ogni quanto

**Ogni 3 giorni**, dentro la notte unica (nessuna sessione in più). Lo dice `giro.json` del motore:
giro se sono passati almeno `ogni_giorni` giorni da `ultimo_giro` (`null` = la prima notte utile).

Perché 3 giorni: uno Short prende quasi tutte le sue views nelle prime 48-72 ore, quindi prima non si può giudicare
un cambio; 3 giorni danno ~3 video Storia e ~18 Mappamondo da confrontare. Nelle notti senza giro si risparmiano i
crediti del lavoro lungo.

**Notti senza giro:** solo copioni (come dice il `docs/claude-qui.md` del canale) e una riga in `data/prossima_notte.md`.
Niente statistiche, ricerca, autocontrollo a 1 fps, rapporto lungo: si fanno nella notte di giro.

## La notte di giro

0. **All'inizio della notte** (prima dei copioni) lancia lo studio dei concorrenti, così è pronto dopo:
   `gh api -X POST repos/DeployGio/motore/actions/workflows/studia.yml/dispatches -f ref=main`
   (5-10 minuti, Actions, 0 crediti). Salva in `data/studio/` di ogni canale.
1. **Prima i copioni di tutti i canali**, come sempre, entro le 05:30.
2. **Poi, per ogni canale** (massimo ~30 minuti a canale):
   a. **I nostri numeri.** `data/views.json` (views vere; confronta `views_ora` solo fra video della stessa età, almeno
      48 ore online) e `data/statistiche.json` (solo la ritenzione `averageViewPercentage`, video di almeno 3 giorni).
      I 3 migliori e i 3 peggiori degli ultimi 3 giorni: cosa hanno in comune (argomento, prima frase, titolo,
      durata, formato, voti `qualita` in `data/esecuzioni.json`).
   b. **Il cambio del giro scorso.** Se in `data/miglioramenti.md` c'è una prova aperta: i video con il cambio sono
      andati meglio della mediana degli altri a pari età? Sì: diventa regola. No o dati troppo pochi (< 200 views per
      video): si toglie o si prova un altro giro, al massimo 2 giri.
   c. **Gli altri.** `data/studio/shorts.json` e `canali.json`: gli Short più visti dei canali simili, con titolo,
      views, durata, e le miniature in `data/studio/miniature/` (guardale: sono il primo colpo d'occhio). Cerca 1-3
      cose che loro fanno e noi no: argomenti che tirano, come sono scritti i titoli, cosa si vede subito, durata,
      formati che tornano. Tieni solo quelle che stanno nell'idea del canale (config `canale.nicchia`).
      Le ricerche portano anche roba fuori tema (trailer, sport...): saltala, e se è troppa migliora le frasi in
      `canali.json` del motore (campo `studio.ricerche` del canale).
   d. **Un solo cambio per canale per giro**, il più promettente fra a, b e c: una regola di copione o di titolo in
      `data/regole.md`, oppure idee nuove in cima alla coda degli argomenti. Scrivi in `data/miglioramenti.md`:
      data, cosa cambia, da dove viene (nostri numeri / concorrente con link), come lo giudichi al giro dopo.
3. **Mappamondo non deve peggiorare** (è il canale che va meglio): il cambio si prova SOLO su UN video al giorno
   (il video "test" del suo `docs/claude-qui.md`), mai su tutti. Diventa regola solo se al giro dopo quei video
   vanno meglio. Non si toccano globo, voce, montaggio e formato di casa.
4. **Attrezzi del motore: al massimo UNO per giro**, solo se il punto 2c mostra qualcosa di visivo che gli altri fanno
   e noi non sappiamo fare (un tipo di animazione, di scena, di testo a schermo). Seguendo `docs/regole-motore.md`:
   ramo, interruttore spento di default, prova di OGNI canale (gli altri canali devono restare identici), poi `main`,
   poi accendilo solo nel canale che lo vuole (per Mappamondo: solo sul video test). Se non c'è tempo: scrivi l'idea in
   `data/prossima_notte.md` sotto "Per il motore" e falla al giro dopo.
5. **Rapporto corto** in ogni canale: `data/rapporti/giro-AAAA-MM-GG.md`, 5-10 righe in italiano semplice:
   numeri (migliori/peggiori), cosa fanno gli altri, cambio fatto, cambio giudicato, attrezzo aggiunto.
   Nel riassunto finale della notte: 1-2 righe per canale sul giro.
6. **Segna il giro fatto:** in `giro.json` del motore metti `ultimo_giro` = data di oggi (AAAA-MM-GG), push su `main`.

## Cosa non si fa

- Niente video scaricati dei concorrenti: solo elenchi pubblici, numeri e miniature (lo studio non usa la quota
  YouTube API, che serve agli upload).
- Non copiare: prendere l'idea (argomento, struttura, ritmo) e farla a modo nostro, con fatti veri.
- Mai più di un cambio per canale per giro: altrimenti non si capisce cosa ha funzionato.
- Un canale nuovo: aggiungi in `canali.json` il campo `"studio": {"ricerche": [...]}` con 8-15 frasi di ricerca
  della sua nicchia (anche in inglese) e il giro lo prende da solo.
