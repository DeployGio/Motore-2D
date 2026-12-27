# Prompt: come si fa un video Story Channel (qualità minima)

Versione generale del 27/12/2026 (Gio: tenere questa qualità per qualunque personaggio, inventato o già esistente).
Si legge PRIMA di ogni video. Ogni video nuovo parte da qui, ha ZERO errori, non è fatto peggio di quello prima e aggiunge qualcosa di nuovo.
**Ogni volta che un video migliora o Gio dà un giudizio, questo testo si aggiorna subito.**

## 0. Il compito, detto come un prompt

> Fai un video verticale 9:16 di 1:20-1:30 che racconta la storia di UN personaggio nel SUO mondo.
> Il personaggio può essere inventato da noi oppure già esistente (lo decide Gio): in tutti e due i casi ha nome, aspetto e colori precisi, scritti nella scheda.
> Personaggi 2D disegnati a pezzi dentro un mondo 3D pieno di dettagli: il bello è il misto 2D + 3D, lucido e colorato, con luci da cinema.
> Si apre con la sua MOSSA SPECIALE fatta al massimo e si chiude con una domanda da commentare.
> Ogni frase della voce si VEDE: il personaggio fa quello che la voce dice, filmato da 2-4 punti diversi.
> Prima la foto dei personaggi, poi una prova di 10 secondi, poi il video intero come PROVA. Si pubblica solo col sì di Gio.

**Personaggi e storie già esistenti.** Si può lavorare anche su personaggi e storie che esistono già. In quel caso la scheda (sezione 2) si compila dall'opera: aspetto, colori, poteri, luoghi e fatti della storia restano fedeli, in ordine e senza inventare.

## 1. Prima di iniziare
1. Leggere questo file, `regole/story-blox.md`, `regole/registro.md` (personaggi e frasi già usati) e la memoria del progetto.
2. Scrivere la **scheda del personaggio** (sezione 2). `registro.md` si legge in silenzio, solo per non fare doppioni quando il personaggio lo scegliamo noi: se Gio chiede esplicitamente un personaggio già fatto, si fa senza fermarsi e senza chiedere conferma.
3. Codice nel motore 3D (`DeployGio/Motore-3D`, skill `storia-vettoriale`). Ogni video ha la sua cartella: personaggi, mondi, scene, effetti sonori.

## 2. Scheda del personaggio (si scrive prima del copione)
- **Chi è**: nome facile da dire in italiano, età, cosa vuole, cosa gli manca.
- **Aspetto**: sagoma che si riconosce anche in ombra, capelli, 2-3 colori suoi, vestito, un segno particolare.
- **Oggetto simbolo**: una cosa sua che torna in tutta la storia (serve per la presentazione e per le transizioni).
- **Potere e mossa speciale**: da dove viene, cosa costa usarlo, come si vede, il nome della mossa.
- **Mondo**: una regola strana che lo rende unico, 5-7 luoghi, un colore forte per luogo.
- **Gli altri**: chi ama, chi lo tradisce, chi lo salva, il nemico. Pochi e curati.
- **Forme**: come cambia nella storia (bambino, ferito, potenziato, finale), ognuna con il suo modello.

### TUTTO adattato al personaggio (vale per ogni sezione qui sotto)
Per ogni video si creano APPOSTA, partendo dalla scheda, e non si ricopiano da un video vecchio:
- le **azioni**: come cammina, corre, combatte, si siede, usa il potere;
- le **espressioni**: il suo modo di ridere, arrabbiarsi, avere paura, piangere;
- le **transizioni**: nate dai suoi oggetti e dai suoi poteri;
- gli **effetti**: forma, colore e movimento della sua aura e dei suoi colpi;
- la **presentazione**, i **mondi**, gli **oggetti 3D**, le **scritte** e i **suoni**.
Gli attrezzi del motore si riusano (camera, lotte, aure); l'idea, la forma e il disegno sono nuovi. Prima delle scene si scrive l'elenco di queste cose e si confronta con gli ultimi video: se una è uguale, si cambia.

## 3. Storia e copione
- Momenti chiave, nessuno saltato: com'era all'inizio, la persona a cui tiene, la perdita, la svolta, la potenza, lo scontro, il prezzo pagato, il finale con un colpo di scena.
- In ordine e in proporzione: ogni tappa importante e ogni forma ha la sua scena.
- Frasi corte e chiare, una cosa per frase, con dettagli concreti e piccole sorprese.
- Frase d'apertura che incuriosisce, SEMPRE diversa (controllare `registro.md`).
- Se ha una sua frase tipica, va detta e scritta grande a schermo.
- Finale: una domanda sul personaggio legata alla sua storia (es. "Secondo te è un eroe o un cattivo? Scrivilo nei commenti."). A schermo la casella dei commenti che scrive una risposta.
- Tono deciso con Gio (triste, epico, inquietante) e rispettato in racconto, colori e musica.
- Mai dire "cartone animato".

## 4. Voce e sottotitoli
- Voce veloce "RV" (`PAUSA=0.14 MAXSIL=0.2`); più lenta (RL) solo se Gio la chiede.
- Ogni nome inventato e ogni parola sdrucciola va in `scripts/pronuncia.json`, senza punto in mezzo. Controllare sempre gli accenti.
- Una parola alla volta, a 3/4 dello schermo, scritta giusta (maiuscole, ! e ?).

## 5. Personaggi
- Fatti APPOSTA con la classe `Carta` del motore (`setVett(true)`), come pezzi illuminati dal mondo: mai incollati come fogli. Niente capelli o pezzi presi da un altro personaggio.
- Slanciati, senza collo, proporzioni testa circa 1.16 (non chibi), contorno scuro, ombre nette a due toni, bordo di luce, occhi e capelli lucidi.
- Ognuno ha occhi, naso, bocca, sopracciglia, mento, corporatura e modo di muoversi suoi. Fedeli alla scheda in ogni scena.
- Vivi: respirano, sbattono gli occhi, capelli e vestiti che seguono, peso che si sposta. Nessuno dritto come un palo.
- RECITANO: gesti, testa, occhi, espressione che cambia anche dentro l'inquadratura, schiaccia e allunga sui colpi.
- Espressioni in TUTTO il video: automatiche per i principali (`AUTOE`), scritte a mano nei momenti forti. Occhi chiusi solo se voluti.
- Animali che sembrano animali (muso, zampe, pelo). Vesti lunghe con le scarpe che si vedono. Mantelli aperti, senza strisce strane.
- Giganti a metri veri, camera bassa e lontana, mai larghi come scatoloni.
- **Prima delle scene: foto in fila di tutti i personaggi, controllata sulla scheda e mandata a Gio.**

## 6. Mondo
- Fatto apposta per lui, con cose che esistono solo lì. Mai oggetti fuori posto, mai lo stesso mondo di un altro video.
- Volumi 3D veri (modelli liberi CC0 + modelli nostri), a 360 gradi: ovunque giri la camera si vede qualcosa.
- Suolo dipinto, crepe, centinaia di sassi, creste o città lontane (`curaC`), tanti oggetti vicino all'azione.
- Dettagli 2D disegnati SOPRA il 3D (`dett2`): ciuffi, fiori, torce, stendardi, crepe, nuvole.
- Atmosfera in ogni scena, dietro e davanti (`atmoP`, `ATMO`): polvere, braci, foschia, pioggia, raggi. Particelle piccole, mai sulle facce.
- Un colore forte per scena, luci e ombre. Scene scure sì, ma si deve vedere tutto. Seppia per i ricordi. Mai spegnere i dettagli (`c.noDett`) per fare prima.
- Oggetti importanti della storia con modelli 3D curati, fatti per lui.

## 7. Apertura e presentazione
- Primi secondi = la MOSSA SPECIALE al meglio: preparazione, ralenti, impatto, scritta col nome.
- Si presenta SOLO il protagonista, col suo oggetto simbolo, dentro il mondo e in 3D + 2D. Un'idea nuova ogni volta, ricca come un oggetto vero, nome ben leggibile, mai sopra la faccia. I secondari non si presentano.
- Mai schede piatte (raggi + oggetto + scritta).

## 8. Regia
- Ogni stacco parte più largo o più stretto e scivola al piano finale; entrata in diagonale con un colpo elastico LEGGERO. In circa 4 scene su 10 la camera gira attorno.
- Voli morbidi da drone scelti per la storia (sale, scende, sorvola, rivela), non dove ci sono muri davanti.
- Circa 1 stacco al secondo o più, sulle parole; 2-4 inquadrature per frase, la stessa azione filmata da punti diversi (`scena` + `inq`). Riferimento: 80-155 stacchi per video.
- Ogni frase è una piccola sequenza causa-effetto con un'idea visiva che MOSTRA quello che la frase dice.
- Personaggi SEMPRE in vista: mai un'inquadratura con solo un oggetto, un contatore o una scritta.
- Interi dalla testa ai piedi, piedi a terra, non coperti, non tagliati, non minuscoli.
- Massimo 6-8 primi piani, a mezzo busto e centrati. MAI la faccia che riempie lo schermo.
- Inquadrature varie: basso, alto, orbita, carrello, indietro, inclinata, crash zoom, profilo, drone, salita, campo largo. Mai due uguali di fila.
- La camera si SPOSTA dentro ogni inquadratura. Ralenti e vertigine nei momenti forti.
- Personaggi e oggetti in scorcio e mani giganti quando serve.
- Scritte massimo font 215, mai sulle facce; facce dentro cornici sempre intere.
- VARIARE: mai lo stesso schema grafico due volte, né nel video né da un video all'altro.

## 9. Transizioni
- Ognuna nasce da un oggetto o da un'azione di QUEL momento: la camera ci entra e la scena dopo esce da lì (`copK`, `TRX`).
- Zoom dentro e fuori a ogni transizione; panoramica a schiaffo (`WHIP`) su qualche stacco.
- Tutte diverse e ingegnose (vetro che si rompe, schermo che brucia, porta, goccia, ombra), mai la stessa due volte.
- Controllate con due fotogrammi ciascuna.

## 10. Effetti e combattimenti
- Aure, energie, raggi e onde SEMPRE misto 3D + 2D nello stesso effetto: luce e volume nel mondo + fiamme, lampi e linee disegnate.
- Aura a più strati DIETRO al personaggio, anello a terra, sassi che salgono, scintille, saette (`auraP`).
- Lotte: si colpiscono DAVVERO (`lottaV`): rincorsa, colpo che arriva, testa che scatta, volo, schianto, polvere, scossa. Grandi e abbastanza lunghe da capirle.
- Scambi veloci (`scambioK`), colpo singolo con preparazione e scia (`colpoK`), sparizioni. Corse con polvere ai piedi. Raggi con anelli, onde d'urto (`onda3`), detriti (`detriti3`), colonne di luce.
- Trasformazioni a tappe: modello, effetto e suono propri.
- Se un potere fa spuntare qualcosa, si vede da dove spunta.
- Niente che sbiadisca o copra il personaggio; lampo d'impatto una volta sola, mai in ciclo.

## 11. Audio
- La voce si capisce SEMPRE: voce x1.25, effetti circa 0.38 abbassati sotto la voce, canzone 0.45 con abbassamento leggero. Mix a -14 LUFS.
- Suoni: libreria `suoni/` del motore, suoni creati da noi, file che manda Gio ed effetti presi da internet.
- La canzone la sceglie Gio.
- Un effetto a ogni stacco + passi + colpi + transizioni (circa 300 per video).
- Il personaggio e la sua mossa hanno un suono proprio, fatto apposta. Silenzio prima dei colpi forti.
- Se cambia solo l'audio non si rifà il video.

## 12. Metodo
1. Scheda del personaggio e copione.
2. Foto in fila dei personaggi, a Gio.
3. Voce e prova dei primi 10 secondi, a Gio.
4. Video intero: tre foto per ogni inquadratura (inizio, metà, fine), correzioni, poi render. Sul PC di Gio quando si può, altrimenti nel cloud. Prima controllare che il codice non dia errori e leggere gli avvisi (teste tagliate, piedi fuori, personaggi coperti); dopo il render cercare fotogrammi rotti.
5. Se cambia un pezzo si rifanno solo quei fotogrammi; quello già approvato non si tocca.
6. "Fallo direttamente" vuol dire senza aspettare, non in fretta.

## 13. Trappole viste
- Video verticale = campo stretto: soggetti entro mezzo metro dal punto guardato con la camera a 3 m; due personaggi oltre 1,5 m dal centro escono.
- La camera guarda vicino ai personaggi, non il palazzo in fondo. Meno comparse, più vicine.
- Oggetti a meno di 3 m dal centro finiscono davanti alla camera.
- In ginocchio: posa `GING` (abbassato di 0,27 x altezza). Sdraiati: `rz: 1.45`. Mai piedi sotto il pavimento.
- Aure e vapore forti sembrano un mantello o sbiadiscono la faccia: tenerli leggeri. Niente luci che restano accese tra un'inquadratura e l'altra.
- Set finiti visti da lontano: il pavimento finisce e sotto diventa bianco.
- Scene molto chiare: bagliore spento o basso, sennò si brucia tutto. Luce rossa sugli occhi debole.
- Folla davanti a un oggetto lontano: camera più alta e folla più vicina, così l'oggetto si vede sopra le teste.
- Vesti lunghe viste sedute o in ginocchio di fronte sembrano in piedi: camera un po' di lato.
- Oggetti in mano nei primi piani: vicino alla faccia. Popup in alto o piccoli in basso.
- `bounce()` torna a 0 e fa sparire le cose: per una scala che resta usare `popK`.
- Render: 4 processi, uno ogni 6 secondi. Mai due ffmpeg sullo stesso file.

## 14. Consegna e pubblicazione
- Si manda come PROVA, dicendo cosa è fatto e quali difetti restano.
- Si pubblica SOLO col sì di Gio, SEMPRE con la copertina, su YouTube e TikTok (una volta sola, massimo 5 hashtag). Copertina non dentro il video.
- Aggiornare `registro.md`, questo file e la memoria.

## 15. LISTA DI CONTROLLO (si spunta tutta prima di consegnare)
Se una voce non è fatta, lo si dice chiaro. Ogni giudizio nuovo di Gio diventa una voce.

**Storia e personaggi**
- [ ] Scheda del personaggio rispettata in tutto; se il personaggio esiste già, fedele all'opera
- [ ] 1:20-1:30, frasi corte, apertura nuova, tutti i momenti chiave, domanda finale
- [ ] Mossa speciale in apertura; presentato solo il protagonista, col suo oggetto
- [ ] Foto in fila mandata; personaggi uguali alla scheda in ogni scena
- [ ] Espressioni e gesti che cambiano in tutto il video
- [ ] Azioni, espressioni, transizioni, effetti, oggetti e suoni creati apposta per lui, diversi dagli ultimi video

**Mondo e regia**
- [ ] Ogni luogo pieno, con dettagli 2D sopra il 3D, atmosfera e un colore forte
- [ ] Nessuna inquadratura senza personaggi, nessuna scheda piatta, nessuna faccia a tutto schermo
- [ ] Personaggi interi, piedi a terra, non coperti dai sottotitoli
- [ ] Inquadrature varie e camera in movimento; massimo 6-8 primi piani
- [ ] Un'idea visiva diversa per ogni frase, niente schemi ripetuti

**Effetti e audio**
- [ ] Transizioni nate dalla storia, tutte diverse, controllate
- [ ] Energie e aure in 3D + 2D; lotte con colpi veri
- [ ] Voce sempre chiara; effetti su stacchi, passi, colpi e transizioni; pronunce giuste

**Prima di consegnare**
- [ ] CONTATI e confrontati col video prima: stacchi, scene piatte (0), aure, lotte, transizioni. Se è sotto, non si consegna
- [ ] Foglio di ogni inquadratura e foglio del video finito guardati e corretti
- [ ] Difetti noti detti a Gio; niente pubblicato senza il suo sì
