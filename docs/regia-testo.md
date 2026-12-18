# Regia del testo: ogni idea con il racconto migliore

Gio 18/12: "il motore dovrebbe prima capire che video stai facendo, poi far fare una ricerca che non costa tanto,
come se preparasse il testo ogni volta". Quindi niente stampo fisso uguale per tutte le idee: per **ogni copione** la
sessione Claude (abbonamento, 0 crediti API) prepara una **regia** su misura e solo dopo scrive il testo.
Il testo resta **semplice**: frasi corte, parole di tutti i giorni. Cambia il *modo* di raccontare, non la difficoltà.

Attrezzo: `scripts/regia_testo.py`. **Interruttore** `regia_testo` nel `config.yaml` del canale:
- `"su_misura"` (o `true`): tutta la procedura qui sotto. Per ogni **canale nuovo** si parte così.
- `"fisso"`: il canale sa già come raccontare (Mappamondo). Il motore impara il suo modo dai copioni
  (`data/regia/canale.md`) e lo tiene: niente ricerca, niente campi nuovi, i video escono come prima.
- senza la riga: spento, il comando non fa niente.
Gio 18/12: per Storia e Mappamondo non si rifà niente da capo: si salva quello che è già stato cercato e deciso
(Storia: `data/regia/crimine-moderno.md`; Mappamondo: `data/regia/canale.md` in modo fisso). Per i canali nuovi sì.
Non tocca montaggio, voce, durata o validatori.

**Non una ricerca per ogni video.** La ricerca si fa **una volta per tipo di storia** (es. "colpo di un hacker",
"ascesa e caduta di un boss") e diventa una **ricetta** salvata nel repo del canale, `data/regia/<tipo>.md`. I video
dopo, dello stesso tipo, riusano la ricetta e cambiano solo i dettagli: così il canale resta coerente e costa poco.
**Canale nuovo:** basta accendere l'interruttore. Il motore legge nicchia, tono e copioni di quel canale, e le ricette
nascono man mano che arrivano tipi di storia nuovi. Niente regole scritte a mano per ogni canale.

## I passi (per ogni copione, 5-10 minuti)

**1. Capire che video è.** Dal repo del canale (il dossier crea da solo `data/regia/canale.md` la prima volta;
`regia_testo.py impara` la aggiorna):
`CANALE_DIR=$PWD python3 <motore>/scripts/regia_testo.py dossier --idea "<argomento>"`.
Stampa chi è il canale (nicchia, tono, pubblico, durata) e **che tipo di testo fa davvero**, letto dagli ultimi
copioni: formati usati, parole per scena, come iniziano e come finiscono. Vale anche per un canale nuovo: il motore
non presume niente, guarda cosa fa quel canale.

**2. Capire l'idea.** Rispondere, una riga ciascuna:
- la **domanda** che lo spettatore avrà in testa dopo la prima frase;
- la **risposta** (o il momento "non ci credo") che arriva alla fine e la chiude;
- l'**emozione** principale (stupore, tensione, ironia, tenerezza, rabbia, gioco...);
- cosa rende l'idea **diversa** dalle altre dello stesso tipo.

**3. Ricetta del tipo di storia.** Il dossier elenca le ricette già salvate in `data/regia/`: se una va bene per
l'idea si usa quella, **niente ricerca**. Solo per un tipo di storia nuovo: ricerca breve (2-3 ricerche web): come viene raccontata *meglio* una storia di
questo tipo o su questo argomento. Video o articoli che funzionano (titoli e testi di Shorts/reel con molte views,
trascrizioni, pezzi di giornalisti bravi). Annotare **cosa fanno** che si può usare qui: da dove partono, cosa
tengono nascosto e fino a quando, che ordine seguono, come chiudono. Non copiare frasi: prendere il meccanismo.
Se la ricerca non trova niente di utile, si va avanti con il proprio ragionamento. Salvare il risultato in
`data/regia/<tipo>.md` (prima riga = titolo del tipo; poi domanda tipica, forma, come si apre, cosa si tiene
nascosto, come si chiude, 1-2 esempi con link), così il prossimo video di quel tipo lo trova pronto.

**4. Scegliere la forma** che serve a *questa* idea (esempi, non un elenco chiuso; il motore propone le più adatte
al tipo di video nel dossier):
- colpo o piano: obiettivo -> piano -> intoppo -> svolta -> prezzo;
- ascesa e caduta: da nessuno a capo -> l'errore che lo tradisce;
- caccia: chi scappa, chi insegue, l'indizio che lo frega;
- mistero / perché: la domanda, le risposte sbagliate, quella vera;
- fatto assurdo: dire l'assurdo -> come ci si è arrivati -> come funziona oggi -> il dettaglio in più;
- trucco o meccanismo: mostrare l'effetto -> smontarlo passo per passo;
- giro per paesi / classifica: **una** domanda che tiene insieme le tappe, ogni tappa con il suo perché o
  il suo contrasto, la più sorprendente per ultima (non un elenco di nomi);
- quiz / indovina / vero o falso: sfida -> indizi che crescono -> pausa -> risposta -> il bonus che nessuno sapeva.

**5. Scrivere la regia nel copione**, campo nuovo `"regia"` (lo leggono solo le persone e il controllo):
```json
"regia": {
  "tipo_video": "crimine moderno, racconto lungo",
  "domanda": "Chi c'era davvero dall'altra parte del telefono?",
  "risposta": "L'FBI: il telefono più sicuro era della polizia.",
  "emozione": "tensione che diventa beffa",
  "forma": "trucco: mostrare l'effetto, poi smontarlo",
  "perche_questa_forma": "il bello è scoprire che i narcos si sono fregati da soli",
  "ricetta": "data/regia/trucco-alla-polizia.md",
  "agganci_provati": ["Il telefono dei narcos era dell'FBI.", "Dodicimila narcos hanno comprato lo stesso telefono.", "..."]
}
```
Scrivere almeno 3 agganci di tipo diverso (fatto assurdo, domanda, conseguenza per chi guarda...) e tenere il migliore.

**6. Scrivere il testo seguendo la regia.** Le regole del canale restano quelle (durata, formati, animazioni).
Tre cose valgono per tutti perché sono quelle che fanno sembrare "intelligente" un testo:
- ogni frase o porta verso la risposta o alza la posta: tra due frasi ci sta "ma" o "quindi", non "e poi";
- ogni frase dice quello che si vede in quel momento;
- l'ultima frase risponde alla domanda dell'inizio, con parole dell'inizio.

**7. Controllo gratis:** `CANALE_DIR=$PWD python3 <motore>/scripts/regia_testo.py controlla data/copioni_pronti/FILE.json`.
Solo avvisi, mai blocchi: regia mancante, frasi in elenco, poche svolte, finale che non torna all'inizio.
Poi rileggere il testo ad alta voce come uno che non sa niente dell'argomento.
