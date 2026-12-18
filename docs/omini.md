# Motore "omini" (video/src/Omini.tsx) — formato del copione

Stile scelto da Gio il 15/12 per TUTTI i video. Esempio completo: `docs/omini_esempio.json`.

Ogni scena: `"visuals": [{"tipo": "omini", "valore": N, ...}]` con N = indice della tappa (di solito = indice scena).
Scene consecutive "omini" diventano un'unica animazione senza tagli: la camera vola da una tappa all'altra.

```json
"omini": {
  "personaggi": {
    "zar":    {"tipo": "zar", "baffi": true, "colori": ["#1F3A68", "#E8C14A"]},
    "seward": {"tipo": "mercante", "capelli": "#BBBBBB"}
  },
  "tappe": [ { ...tappa 0... }, { ...tappa 1... } ]
}
```

**Tipi di omino:** re, regina, papa, imperatore (bicorno), zar, soldato, navigatore, esploratore, contadino, colono,
scienziato, mercante (cilindro), monaco, cercatore, faraone, samurai, romano (alloro), generico, donna,
mafioso (gessato + borsalino), poliziotto (berretto + stella), giudice (toga), politico (giacca e cravatta),
detective (impermeabile + cappello), carcerato (righe), ragazzo (cappellino), giornalista,
hacker (felpa col cappuccio), cavernicolo (pelle maculata, capelli arruffati; con `barba`).
Tutti hanno scarpe che si muovono quando l'omino cammina (`verso`).
Opzioni: `colori` [veste, dettaglio], `pelle`, `capelli`, `barba`, `baffi`.

**Umori** (omini e facce dei paesi): happy, angry, shock, sly, sad, calm.

## Una tappa (tutti i campi sono facoltativi)
| campo | cosa fa |
|---|---|
| `camera: [lon, lat, ampiezza]` | centro e larghezza in gradi di longitudine (8 = stretto, 70 = continente). Se manca resta quella di prima |
| `anno: 1867` o `"45 a.C."` | grande in alto; tra due numeri gli anni scorrono. `null` = nascosto |
| `paesi: {"Italia": "#E0352B"}` | paese colorato (nomi italiani di `video/public/countries.json`). Oggetto: `{colore, faccia, fumetto, dove, scala, taglio}` |
| `taglio: [lonMin, latMin, lonMax, latMax]` | colora solo quella parte (es. Alaska: `"Stati Uniti d'America#alaska"` con taglio `[-180,50,-141,73]`; il testo dopo `#` è solo un'etichetta). Se cambia tra tappe, il bordo avanza piano |
| `omini: [{chi, dove/schermo, umore, fumetto, oggetto, verso, scala, gira, ritardo}]` | `chi` = chiave in personaggi. Se lo stesso `chi` c'è nella tappa dopo, cammina fin lì. `verso` = cammina durante la tappa. `gira` = guarda a sinistra |
| oggetti in mano | penna, bandiera, pergamena, soldi, spada, fucile, cannocchiale, libro, piccone, valigetta, manette, giornale, microfono, telefono, lente, martelletto, pizza |
| `fumetti: [{dove/schermo, testo, ritardo}]` | fumetti liberi (città, folla, giornali) |
| `linee: [{tipo, punti, colore, nave, etichetta, id}]` | tipo `rotta` (tratteggio dorato che si disegna per tutta la tappa; `nave` = colore della vela), `freccia` (avanzata, esercito), `riga` (confine luminoso), `confine` (tratteggiato) |
| `zone: {lon, ovest, est}` | metà del mondo tratteggiate di due colori (stile Tordesillas) |
| `etichette: [{dove, testo}]` | scritte a mano sulla mappa |
| `numeri: [{id, a, da, testo, dove/schermo}]` | pillola che conta (decimali come in `a`: 7.2, 1.57). Stesso `id` nella tappa dopo = continua a contare |
| `cartello: {sopra, testo, dove/schermo, colore}` | cartello tipo "LINGUA UFFICIALE / PORTOGHESE" |
| `oggetti: [{tipo, dove/schermo, testo, sopra, colori, scala, id}]` | calendario (sopra=mese, testo=giorno; stesso `id` = i numeri scorrono), soldi, oro, corona, bandiera (colori, testo "h" = righe orizzontali, "croce" = croce nordica [fondo, croce], "acero" = foglia al centro, per il Canada [rosso, bianco, rosso]), nave, esplosione, cuore, x, spunta, ghiaccio, fuoco, isola (testo = nome), ?, !, auto (colori = carrozzeria), sirena, sbarre, tribunale, palazzo (testo), giornale (sopra = testata, testo = titolo), valigetta, diamante, manette, pizza, maiale, cane, gatto (colori = pelo), torre (Torre Eiffel; testo = cartellino), moneta (gira; sopra = anno, testo = scritta; colori = metallo), computer (portatile con codice che scorre; testo = scritta rossa che lampeggia, es. "HACKED"; colori = colore del codice), bitcoin (moneta che gira), dinosauro (T. rex che cammina e apre la bocca; colori = [pelle, creste]), meteorite (con scia di fuoco), osso (fossile), bottiglia (dondola; colori = [vetro, tappo], testo = etichetta corta), pesce (nuota; colori = [corpo]), popcorn (barattolo a righe; colori = [righe], testo = scritta) |

`dove` = [lon, lat] sulla mappa; `schermo` = [x, y] in pixel (1080x1920). Le facce stanno sul punto dell'etichetta del
paese se manca `dove`. I sottotitoli stanno da y 1250 in giù: personaggi a schermo con i piedi entro y ~1150.
Centrare bene (Gio 16/12): la scena deve stare centrata, con lo stesso margine a sinistra e a destra; niente omini,
facce o fumetti attaccati o tagliati al bordo (il motore riporta dentro tutto ciò che sta entro 90 px dal bordo).
Le isole piccole (Sant'Elena, Diomede) non ci sono nella mappa: usare l'oggetto `isola`.

Suoni: automatici da cosa cambia tra le tappe (`sfx._omini`): whoosh se la camera si sposta, pop per omini, facce e
fumetti, tic per anni e numeri, fruscio+colpo per righe e frecce, onde per le navi, monete per soldi/oro.

## Prova a fotogrammi (0 crediti)
`cd video && npm ci` (una volta), poi `python3 scripts/prova_omini.py data/copioni_pronti/COPIONE.json` e guarda
`/tmp/omini-foglio.jpg` (un fotogramma per tappa, ~30 s di render).

## Trappole viste nelle prove (16/12)
- `verso` è sempre [lon, lat], anche se l'omino usa `schermo`: con `schermo` + `verso` in pixel l'omino sparisce dallo
  schermo. Per farlo camminare usa `dove` + `verso` in gradi.
- Pillole `numeri` e `cartello` in basso (`schermo` [540, 1150]): a metà schermo coprono i fumetti degli omini.
- La faccia di un paese sta su `dove`: mettila lontana dagli omini (y ~1000) e dagli oggetti grandi, se no si sovrappone.
- Le scritte di `isola`/`torre` stanno sotto l'oggetto: tienilo sopra y ~500 se in basso ci sono omini.
- Zoom stretto su un solo paese (camera 5-12) = schermo tutto di un colore: preferisci un'inquadratura con un po' di mare o un vicino,
  oppure accendi la regione di cui parla la voce con un `taglio` di un altro colore (17/12: `"Stati Uniti d'America#nd": {"colore": "#F2B705", "taglio": [-104.05, 45.94, -96.55, 49.0]}` per il Nord Dakota).
- (17/12) Il centro della camera finisce nel terzo alto dello schermo: per vedere un paese a metà schermo metti la latitudine della camera un po' più a nord del paese.
- (17/12) Due omini con `dove` vicini (meno di ~0,8 gradi con camera 5) si sovrappongono: allontanali o usa `schermo`.

## Scene disegnate al posto della mappa (Gio 18/12, video/src/Scenari.tsx)
Nella tappa: `"sfondo": "strada"` oppure `{"tipo": "citta", "fuoco": true}`. Copre la mappa con una scena viva (dissolvenza
0,5 s, zoom lento). Tipi: `strada` (notte a Los Angeles: palme, villette, lampioni, rete), `case` (case popolari al tramonto,
`colori` = tinta dei 3 palazzi, es. blu/blu/rosso per i territori), `sala` (archi, tappeto, tavolo: firme e riunioni),
`festa` (lucine, fari blu e rossi, coriandoli, barbecue), `citta` (skyline; `fuoco: true` = rivolta lontana, fumo, elicottero).
Tutto si posiziona con `schermo`: piedi degli omini a y 1120, cartelli a y ~500 (sotto l'anno), oggetti in alto 380-760.
Senza `sfondo` la tappa torna sulla mappa (si possono alternare).
- Omino con `"bandana": "#1D5FD1"` nei personaggi = bandana al collo del colore della gang.
- Oggetti nuovi: `trattato` (le righe si scrivono, poi due firme; `colori` = [firma 1, firma 2], `testo` = titolo),
  `stretta` (stretta di mano; `colori` = [manica sx, manica dx]), `bandana` (`colori` = [colore]), `note` (nota musicale).
- `verso_schermo: [x, y]` fa camminare un omino posizionato con `schermo`.
- `"omini": {"riavvolgi": true}` = finale che si riavvolge fino al primo fotogramma; `"copertina_tappa": N` = tappa per la copertina.
Esempio completo: docs/esempio_crimine_watts.json.

## Azioni degli omini (Gio 18/12: "una vera animazione 2D", si deve VEDERE cosa succede)
Nell'omino della tappa: `"azione": "pugno"` (+ `"azione_da": 0.3` = secondi dall'inizio della tappa). Braccia snodate,
corpo che si piega, effetti e suoni sincronizzati (clipping/sfx.py `_azioni`, stessi tempi di `COLPI` in Omini.tsx).
- `pugno`: colpi ripetuti col braccio verso dove guarda (senza `gira` = verso destra), "POW!" giallo; chi colpisce si
  disegna sopra. Mettere il bersaglio a ~260 px, girato verso di lui, con `"azione": "colpito"` (rinculo + stelline).
- `cade` (cade all'indietro con polvere e tonfo), `a_terra` (sdraiato con le stelline), `corre` / `scappa` (corsa con righe
  di velocità e passi veloci; con `verso_schermo` si sposta), `braccia_su` (mani in alto: arresto), `esulta` (salta,
  folla che urla), `indica`, `spinge`, `parla` (gesticola), `lancia`, `ammanettato` (suono di manette), `conta_soldi`.
- Niente armi da fuoco puntate né sangue (monetizzazione): risse cartoon sì, sparatorie mostrate solo con oggetti
  (`esplosione`, `sirena`) o fuori scena.
- Ogni scena disegnata ha anche il suo suono di fondo (festa = cassa ritmata, città in fiamme = sirena e crepitio, strada = sirena lontana).

## Personaggi da cartone animato (Gio 18/12 notte: "non sticker, personaggi da cartone dove sono le persone")
`"omini": {"stile": "cartone", ...}` = al posto degli omini-sticker, persone intere da cartone animato (video/src/Persone.tsx):
proporzioni normali (~520 px a scala 1, piedi a y 1120 con `schermo`), vista di 3/4, braccia e gambe a due segmenti che si
piegano, faccia con sopracciglia, occhi e bocca per `umore`. **Da usare SEMPRE nei video nuovi.**
- Vestiti dal `tipo`: ragazzo (felpa + cappellino), generico, donna, poliziotto (divisa + berretto), mafioso / politico /
  giornalista (giacca e cravatta; mafioso col borsalino), detective (impermeabile), hacker (cappuccio), giudice (toga),
  carcerato (tuta arancione), medico (camice). `colori` = [maglia, accessorio/cappellino, pantaloni]; `pelle`, `capelli`,
  `barba`, `baffi`, `bandana` (al collo), `cappello` = "berretto" / "bandana" / "borsalino".
- Azioni (stesse di sopra, più): `cammina`, `minaccia`, `telefono`, `nasconde` (si accuccia), `barcolla` (ferito, senza sangue).
  `oggetto`: telefono, soldi, valigetta, manette, giornale, computer.
- Scala 1 = persona normale; due persone che si affrontano a ~250 px; chi cade all'indietro va messo con spazio alle spalle.
- Storie drammatiche (Gio 18/12: es. gang che accoltella la persona sbagliata, che corre fino all'ospedale e muore davanti):
  si raccontano TUTTE, ma il momento violento non si mostra: stacco, `barcolla`, sirena, ospedale, faccia triste. Mai armi o sangue a schermo.

## Azioni e scene aggiunte il 18/12 (Gio: "l'animazione deve mostrare esattamente quello che dice la voce")
- Scena `hotel`: camera d'albergo (finestra sulla città, letto, comodino, TV accesa con chiavetta); `testo` = scritta sulla TV.
- Azioni dei personaggi da cartone: `programma` (scrivania con portatile e codice che scorre), `costruisce` (banco con un
  telefono aperto e scintille), `messaggia` (telefono in mano, fumetti di chat che salgono), `fotografa` (flash).
- Oggetti nelle scene disegnate: `scala` 1.5-2.
