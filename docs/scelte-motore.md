# Cosa viene da quale canale (17/12)

Regola di Gio: **la base è Mappamondo**. Dove i due codici erano diversi vince Mappamondo; da Storia restano solo
le cose che Mappamondo non ha, e si accendono solo per i canali "omini".

## Da Mappamondo, per tutti i canali
- Sottotitoli (Captions), mappe (MapScene), globo 3D (Globe), mix audio (voce, musica, effetti), effetti sonori di base.
- Ritmo della voce per format (`voce.ritmo_format`), pause col timer ⏱ per quiz e vero o falso.
- Parole al secondo usate per stimare la durata (2,1).
- Copertine rifiutate da YouTube: anche la coda oraria di Mappamondo.

## Solo per i canali "atlante" (oggi Mappamondo), come prima
- Palinsesto per orario (classico / indovina / vero o falso), varietà degli argomenti, ordine casuale delle tappe.
- Blocco qualità prima dell'uscita (un video difettoso va in `data/da_rifare/`).
- Copertina per format, adesivi e ritagli, formula B, voce scelta dal copione.
- Controllo copioni: `scripts/valida_atlante.py` (identico a quello di Mappamondo).

## Solo per i canali "omini" (oggi Storia), come prima
- Omini, animazioni continue (Continuo, Entrata dal globo, Geo), le scene di storia in più (Story2).
- Fasce orarie (storia / crimine / relax) e copertine per fascia.
- Pronuncia "storia": numeri romani, a.C./d.C., %, km letti per esteso.
- Controllo copioni: `scripts/valida_omini.py` (identico a quello di Storia).

## Cose di Storia NON prese (decidere se aggiungerle)
- Mix audio di Storia, dove anche gli effetti si abbassano sotto la voce (Gio 14/12: "non si capisce").
  Ora vale quello di Mappamondo per tutti.

## Cose da provare dopo il passaggio (una alla volta, misurando)
- Voce e popup di Mappamondo anche su Storia: già attivi con questa base, da guardare nei video di prova.
- Blocco qualità e varietà degli argomenti anche per Storia (`video.blocco_qualita: true`).
- Views vere (`clipping/views.py`, di Storia) anche nella dashboard di Mappamondo: già incluse, non toccano i video.

## Attrezzi aggiunti
- **Foto precise e rimontaggio veloce** (Gio 18/12, dopo il video Serie A rifatto 4 volte). Tutti spenti se non usati:
  - elemento `"file": "File:Nome esatto.jpg"`: prende proprio quella foto di Commons, senza ricerca.
  - elemento `"nel_titolo": "Nome Cognome"`: accetta solo foto con quel nome nel titolo del file (persone precise;
    niente ripiego sul nome breve, meglio nessuna foto che la persona sbagliata).
  - "Monta i video" con `prova` + `solo_foto`: cerca solo le foto e mette `foto-<copione>.jpg` in "anteprime" (pochi minuti).
  - "Monta i video" con `prova` + `riprendi`: riusa voce, tempi, ordine delle tappe e foto del montaggio precedente
    dello stesso copione (release privata "pacchetti" del canale, `clipping/pacchetto.py`); rifà solo ciò che è cambiato.
    Il primo montaggio con `riprendi` (o il foglio foto) crea il pacchetto; senza `riprendi` non si salva niente.
- **Inquadratura sul volto e popup dopo il volo** (Gio 18/12: "teste tagliate", "i pop-up non escono quando li dice").
  Interruttori nel `config.yaml` del canale, sezione `montaggio`:
  - `inquadratura: "volto"`: l'adesivo è un quadrato centrato sulla faccia (YuNet di OpenCV, modello in ~/.u2net);
    per le persone una foto senza faccia visibile passa alla ricerca dopo (resta di riserva).
  - `popup_dopo_volo: true`: l'adesivo non esce mentre la camera vola ancora verso il paese (con i nomi a inizio frase
    usciva in volo, fuori dal paese).
- **Copertina coi protagonisti** (Gio 18/12: "nella copertina non si vedono i calciatori"). Interruttore
  `montaggio.copertina_adesivi: N` (1-4) nel config del canale: la copertina atlante mostra N foto degli adesivi del video
  in cerchi grandi sopra la mappa (`CoverAdesivi` in `video/src/Cover.tsx`). Senza, la copertina resta com'era.
