# Repertorio animazioni

Tutte gratis (Remotion in `video/src`, Python di riserva in `clipping/animate.py`).
Ogni notte "Claude qui" ne aggiunge di nuove quando i copioni ne hanno bisogno (vedi docs/claude-qui.md).

| tipo nel copione | cosa si vede | campi usati | componente |
|---|---|---|---|
| dipinto | foto/dipinto d'epoca (Commons), zoom lento o cartolina; se l'immagine è molto larga (≥1,6:1, es. papiri, battaglie) scorre a tutta altezza (panorama) | cerca, didascalia | PhotoScene / PanoramaPhoto |
| mappa | zoom su un luogo, paese evidenziato, puntina | luogo1 | MapScene |
| mappa_immagine | mappa + foto d'epoca che salta fuori | luogo1, cerca, didascalia | MapScene |
| rotta | linea animata da luogo1 a luogo2 | luogo1, luogo2 | RouteScene |
| titolo | 1-2 parole grandi + sottotitolo | righe, sotto | TitleScene |
| contatore | numero che sale; omini se ≥100 persone/animali/oggetti, quadrante che si riempie per tempo e misure (anni, minuti, km, monete...) | valore, sotto | CounterScene |
| telegramma | foglio scritto a macchina | sotto, righe | TelegramScene |
| linea_tempo | linea del tempo da una data all'altra | righe[0..1], sotto | TimelineScene |
| confronto | due riquadri con VS | righe[0..1], sotto | CompareScene |
| pergamena | pergamena che si srotola, scrittura a mano, sigillo | sotto, righe, didascalia | ScrollScene |
| pannello | armadio di calcolatore antico: relè, lampadine, cavi; zoom su un pezzo, insetto opzionale | righe[0], sotto, valore, didascalia | PanelScene |
| dettaglio | foto d'epoca con cerchio rosso, freccia ed etichetta su un punto (x,y in %) | cerca, luogo1{nome,lon=x,lat=y} | DetailScene |
| vetrina | oggetto in teca da museo con faretto e targhetta | cerca, righe[0]=museo, didascalia, sotto | ShowcaseScene |
| video | clip stock (solo atmosfere senza tempo) | cerca | VideoScene |
| corona | sala del trono con tende di velluto e raggi di luce; corona d'oro con gemme che scintillano scende su un cuscino; nome su nastro rosso (rifatta il 14/12). Solo re e regine europei | righe[0], sotto | CrownScene (Story2.tsx) |
| orologio, navi, fuoco, bandiera | animazioni Python pre-renderizzate | vari | animate.py |
| falena | falena disegnata che vola intorno a una lampadina accesa, polvere nella luce | righe | MothScene |
| giro | volo continuo sulla mappa in rilievo da un paese all'altro: paese acceso in colore vivo, nome grande sopra, nota pop-up, scia del volo | righe = "Paese: nota" (2-5) | TourScene |

Dal 14/12 tutte le mappe (mappa, mappa_immagine, rotta, giro) usano il rilievo ombreggiato Natural Earth II
(pubblico dominio, `video/public/relief.jpg`, rifatto con `scripts/rilievo_mappa.py`) e il paese in colore vivo con il nome scritto sopra (font Anton).

**Nuove a tappe (14/12 notte)** — "valore" = tappa, così lo stesso disegno torna in più scene e si trasforma con la voce:

| tipo nel copione | cosa si vede | campi usati | componente |
|---|---|---|---|
| statua | Statua della Libertà di rame sotto la pioggia del porto; macchie di verderame che si allargano, barra RAME -> VERDE | valore = % di verde a fine scena (0-100), righe[0] = anno, sotto | StatueScene (video/src/Story.tsx) |
| elmo | elmo vichingo di ferro (Gjermundbu): 0 = vero, al museo; 1 = a teatro gli crescono le corna; 2 = corna barrate con timbro | valore = tappa, righe[0], sotto, didascalia = timbro | HelmetScene |
| schieramento | battaglia in stile stampa giapponese: 3 file di archibugieri dietro la palizzata; 1 = pronti, 2 = salve a turno con fumo, 3 = carica di cavalleria che si infrange | valore = tappa, righe[0], sotto | BattleScene |

Suoni (clipping/sfx.py): statua = pioggia; elmo = colpo di ferro / colpo di teatro / timbro; schieramento = micce, salve, zoccoli.
| ingranaggi | ruote dentate di bronzo: 0 = blocco corroso dal mare; 1 = raggi X che rivelano le ruote; 2 = ruote che girano; 3 = quadrante con Sole e Luna (fasi) | valore = tappa, righe[0], sotto | GearsScene (video/src/Story2.tsx) |
| macchina_analitica | colonne di ruote numerate d'ottone (Babbage): 1 = girano; 2 = entra la catena di schede perforate; 3 = escono i risultati (note musicali se didascalia contiene "musica") | valore = tappa, righe[0], sotto, didascalia | EngineScene |
| calendario | pagina OTTOBRE 1582: 1 = mese normale; 2 = dal 5 al 14 barrati e cadono; 3 = giovedì 4 -> venerdì 15 | valore = tappa, righe[0], sotto | CalendarScene |

Suoni: ingranaggi/macchina = scatti di ruote; raggi X = salita; calendario = tratti di penna, giorni che cadono, pop.
| archibugio | bottega del fabbro con forgia e scintille: 0 = katana che luccica; 1 = l'archibugio spara (lampo, fumo, rinculo); 2 = il fabbro disegna la copia sotto l'originale; 3 = zoom sulla vite della canna; 4 = archibugi che si moltiplicano | valore = tappa, righe[0], sotto | MatchlockScene (Story.tsx) |

**Animazioni continue (14/12 notte, Gio: "un'animazione adattata all'idea per tutto il video, più fluida")** — un solo
componente per tutto il video (`video/src/Continuo.tsx`, registro `CONTINUOUS`): `Short.tsx` unisce le scene consecutive
dello stesso tipo in un unico blocco senza tagli, e camera, colori e numeri passano morbidi da una tappa all'altra.
Nel copione basta **1 visual per scena** dello stesso tipo, con "valore" = tappa; niente whoosh tra le tappe (sfx.py).

| tipo nel copione | cosa si vede | campi usati | componente |
|---|---|---|---|
| liberta | la Statua della Libertà nel porto dal 1886 a oggi: anno e barra RAME→VERDE fissi in basso; 0 fuochi 1886 · 1 griglia delle 300 lastre + 2 monete = 2,4 mm · 2 pioggia, piroscafo che fuma, PIOGGIA/SALE/CARBONE · 3 bruna, primo piano · 4 secchio di vernice + prezzo · 5 cartelli di protesta, secchio barrato · 6 buio e "?" · 7 lente: sezione rame + patina, gocce che rimbalzano, scudo · 8 tutta verde · 9 torna il rame (loop col primo fotogramma) | valore = tappa 0-9, righe[0] = testo del cartellino della tappa | LibertyStory |

Per una storia nuova: copia lo schema di `LibertyStory` (tabelle per tappa: colore, camera, anno, meteo + eventi
`stage === n`), aggiungi il tipo a `CONTINUOUS`, `TAPPE` in remotion_render.py, `CONTINUI` in valida_copione.py e sfx.py.
Copione campo `"voce": {"voce": "it-IT-DiegoNeural", "velocita": "+4%", "tono": "-2Hz"}` = voce scelta per la storia.
| torre_pisa | Torre di Pisa dal cantiere del 1173 a oggi: anno + goniometro con i gradi fissi in basso; 0 oggi "?" · 1 cantiere · 2 inclina, terra morbida · 3 guerra, lavori fermi (seppia) · 4 terreno che si assesta · 5 piani alti corretti (lato giallo) · 6 1372 campane · 7 1990 rosso, nastro CHIUSA · 8 piombo + trivelle · 9 −40 cm, 2001 · 10 oggi, turisti (loop) | valore = tappa 0-10, righe[0] = cartellino | PisaStory |
| guerra_emu | Guerra degli Emù, 1932: un solo campo di grano dell'Australia Occidentale per tutto il video (mulino che gira, spighe al vento, polvere, recinto); fissi in basso EMÙ 20.000 · data · SOLDATI 3. 0 mitragliatrice che spara, emù in fuga, piume · 1 veterano che zappa · 2 arrivano gli emù, il recinto cade · 3 camion con soldati · 4 si dividono in gruppetti · 5 pozza, mitragliatrice inceppata con fumo · 6 camion che sobbalza e resta indietro · 7 giornale che arriva girando · 8 cartellini ≈10.000 colpi / <1.000 emù · 9 primo piano: emù con i cingoli, colpi che rimbalzano · 10 corrono ancora (loop) | valore = tappa 0-10, righe[0] = cartellino, sotto (solo 7: sottotitolo del giornale) | EmuStory (Continuo.tsx) |

**Nuove a tappe (15/12)**

| tipo nel copione | cosa si vede | campi usati | componente |
|---|---|---|---|
| statura | stanza con righello in piedi e pollici francesi + centimetri: 1 Napoleone col righello · 2 lente pollice francese vs inglese e sagoma da 1,57 m barrata · 3 accanto al francese medio, ≈ 1,68 M · 4 tra i granatieri col colbacco · 5 vignetta inglese: si rimpicciolisce sul palmo, arriva il cannocchiale | valore = tappa, righe[0] = cartellino, sotto | HeightScene (Story2.tsx) |
| terracotta | 0 esercito davanti al tumulo · 1 siccità e pozzo con 3 contadini · 2 testa d'argilla e punta di freccia · 3 fossa con file di soldati e archeologi · 4 cavalli e carro · 5 sei volti diversi · 6 soldato dipinto che perde i colori · 7 tumulo di notte con fiumi di mercurio | valore = tappa, righe[0], sotto | TerracottaScene |
| sfera | 0 Terra piatta col mare che cade + timbro FALSO · 1 libro De sphaera (1230) con la sfera che gira · 2 nave che sparisce dietro la curva · 3 mano del re col globo crucigero · 4 libro del 1828 dal torchio · 5 rotta: Giappone di Colombo vs vero (×4) | valore = tappa, righe[0], sotto | SphereScene |

Suoni: guerra_emu = raffiche, zampe, motore del camion, scatto a vuoto, giornale, rimbalzi (sfx._emu); le altre usano i suoni generici.
| medico_egizio | 1 papiro che si srotola per quasi 5 metri col metro · 2 visita: polso che pulsa, GUARDA/TOCCA/ANNUSA/POLSO · 3 tre verdetti in cartigli (LO CURO / LOTTERÒ / NON SI CURA) · 4 ferita cucita, miele che cola, api · 5 cervello disegnato sul papiro | valore = tappa, righe[0], sotto | PhysicianScene |

### tordesillas (continua, Geo.tsx) — 15/12, stile "mappa con personaggi"
Modello: short di Gio "Perché in Svizzera si parla italiano?". Un solo mondo: rilievo vero + confini, camera che vola
(CAM per tappa), paesi colorati con una FACCIA che reagisce (Face: happy/shock/angry/sad/sly), omini cartoon (Chibi:
reES, rePT, papa, navigatore, colono, brasiliano; oggetti pen/flag/scroll), fumetti scritti a mano (Bubble, Caveat),
riga luminosa che si disegna, metà del mondo tratteggiate (Hatch), rotte con nave (Caravel), badge-bandiera rotondi,
contatore degli anni in alto. 16 tappe (valore 0-15). Pezzi riutilizzabili per altre storie "perché qui si parla X".

## Entrata comune (tutti i video)
`video/src/Entrata.tsx`, sopra la prima scena per 0,8 s (non ritarda voce né scena): carta con retino e linee di velocità, oblò a fumetto al centro che mostra già la scena e si apre a tutto schermo, stelline nei colori del tema. Suono in `sfx.build` (risucchio + colpo a 0,62 s). Non serve niente nel copione.
