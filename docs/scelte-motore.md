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
- 18/12 (Storia/Clipping, Gio a voce): interruttore `"omini": {"entrata": false}` nel copione = niente "volo dal globo" (né il
  suo suono), il video parte subito dalla prima scena. Senza il campo resta tutto come prima.

## Regia del testo (18/12, Gio: "ogni idea con il racconto migliore, ma per Mappamondo non serve")
- Attrezzo: `scripts/regia_testo.py` (0 crediti) + procedura `docs/regia-testo.md`: prima capire che video è (dai copioni del
  canale), poi una ricetta di racconto per tipo di storia (ricerca una volta sola, salvata in `data/regia/` del canale),
  poi un campo `"regia"` nel copione e un controllo che dà solo avvisi.
- Interruttore: `regia_testo` nel `config.yaml` del canale: "su_misura" (Storia, canali nuovi), "fisso" (Mappamondo: il motore impara il suo modo e lo tiene), senza riga = spento.
  Non tocca montaggio né validatori: i video degli altri canali restano identici.

## Attrezzo: libreria suoni e musica presente (Gio 21/12, spenti di default)
- `montaggio.effetti_sonori: "libreria"`: nell'atlante voli, arrivi, foto e domanda finale usano i suoni di `suoni/` (`clipping/sfx_libreria.py`).
  Elementi del copione: `"suono": "<nome del catalogo>"`. Se la libreria non si carica restano i suoni di `sfx.py`.
- `montaggio.musica_presente: true`: sotto la voce la musica resta a circa -29 LUFS (con il mix di prima scendeva a -46, cioè non si sentiva).
- Prova: input `suoni=1` di "Monta i video". Lo usa: nessuno finché il canale non lo accende.
