# Guida di regia: come si mettono insieme inquadrature, effetti, ritmo e suono

Questa guida spiega come Claude decide la regia di un video quando la persona non la specifica.
Le inquadrature sono in `inquadrature.md`, gli effetti in `effetti.md`.

## 1. Prima di tutto: capire il canale e l'idea

Prima di scegliere qualsiasi cosa si legge `CLAUDE.md` e le regole del repo del canale. **Le regole del canale vincono
sempre su questa guida.** Poi si colloca il video in una delle "intensità" qui sotto:

| Intensità | Tipo di video | Effetti | Camera |
|---|---|---|---|
| 1 Calma | spiegazioni, mappe, curiosità, documentari (es. Mappamondo) | quasi nessun effetto speciale: testi animati, evidenziazioni, zoom morbidi | push lenti, pan sulle mappe, parallasse; uno stacco ogni 3-5 s |
| 2 Storia | "In questa città", storie, serie | 1 effetto forte ogni 5-8 s, sulle svolte | variare i piani, dialoghi con OTS, push sulla tensione |
| 3 Azione | survival, sfide, scherzi, gaming | 1 effetto forte ogni 3-5 s | tracking, grandangolo, shake, slow motion nel clou |

Se non è chiaro, si sceglie l'intensità più bassa che rende bene l'idea. Meglio pochi effetti giusti che tanti a caso.

## 2. La struttura di uno Short (30-75 s) e la regia di ogni parte

| Parte | Tempo | Obiettivo | Regia tipica |
|---|---|---|---|
| AGGANCIO | 0-2 s | fermare il dito che scorre | il fatto più strano subito, CU o EWS spettacolare, crash zoom o kinetic typography, suono forte (vine boom, impatto) |
| SETUP | 2-10 s | chi, dove, regola | EWS/drone → WS → MS, freeze frame con nome, HUD che appare |
| ESCALATION | 10-45 s | ogni 5-8 s succede qualcosa di più grosso | piani che si stringono, effetti sempre più forti, mai due scene uguali |
| CLIMAX | ultimi 10-15 s | il momento più grosso | slow motion / bullet time / shockwave, low angle, silenzio prima del boom |
| FINALE | ultimi 2-5 s | chiudere o lasciare il mistero | pull out o gru che sale, iris out, cliffhanger, oppure loop (l'ultima immagine richiama la prima) |

## 3. Mappa momento → effetto (scelta automatica)

| Momento | Prima scelta | Alternative |
|---|---|---|
| Esplosione, disastro | freeze frame + orbita | shockwave + shake + flash |
| Rivelazione, shock, prezzo assurdo | crash zoom + vine boom | dolly zoom, hit stop + impact frame |
| Cambio di luogo o di personaggio | whip pan | match cut, zoom dentro un oggetto |
| Caduta, salto, momento clou | slow motion | speed ramp, bullet time |
| Colpo, gag fisica | hit stop + impact frame + sticker | shake + squash & stretch |
| Velocità, corsa | motion blur + speed lines | afterimage, tracking grandangolo |
| Numeri, regole, aggancio | kinetic typography | HUD che si aggiorna |
| Momento figo, eroe | orbit dal basso | low angle + slow motion |
| Inizio, luogo nuovo | drone / establishing | gru che scende |
| Errore, horror, teletrasporto | glitch | VHS, dutch |
| Ricordo, "prima" | seppia / flashback | rewind |
| Due cose insieme | split screen | alternanza veloce |
| Finale | iris out | cliffhanger card, pull out |

## 4. Ritmo

- Si cambia inquadratura ogni 1,5-3 s (azione) o 3-5 s (calma). Nessuna inquadratura ferma: c'è sempre almeno un push leggero.
- Gli stacchi cadono **sulle parole forti** (si usa il json con i tempi delle parole) o **sull'azione**.
- Si alternano momenti pieni e momenti di respiro: dopo un effetto grosso viene 1-2 s di inquadratura semplice, così il prossimo colpisce di più.
- **Prima del boom, silenzio**: 0,3-0,6 s senza effetti sonori rendono l'impatto il doppio più forte.
- Niente schermate ferme di titolo o di pausa: il video è sempre continuo.

## 5. Audio della regia

- Ogni effetto e ogni transizione ha un suono (whoosh, impatto, ding, riser, glitch…), messo al fotogramma esatto.
- **Quale suono e quale canzone: skill `suoni-video`** (libreria `suoni/`, 320 effetti con il punto di sincronia).
- **La voce è sempre la più alta.** Gli effetti si abbassano (ducking) quando si parla. Pochi bassi (passa-alto ~150 Hz).
- Suoni ambiente (passi, folla, vento, pioggia) bassi e continui: il mondo non deve essere muto.
- Reazioni vocali del personaggio ("What?!", "Nope.") nelle pause della narrazione, se il canale le usa.
- Suoni meme (vine boom, faaah…) solo se il canale li usa e solo nel loro momento giusto.
- La musica la decide il canale: se le regole dicono "senza musica", non se ne aggiunge.
- Esempio di effetti sintetizzati: `code/audio/sfx_esempio_vetrina.py` (dizionario FX con ~40 suoni).

## 6. Procedura (cosa fa Claude, in ordine)

1. Legge le regole del canale e l'idea o il copione. Decide l'intensità (1, 2 o 3).
2. Divide il copione in momenti (aggancio, setup, escalation, climax, finale) usando i tempi delle parole.
3. Per ogni momento sceglie inquadratura + movimento (`inquadrature.md` §6) ed eventuale effetto (§3 di questa guida), rispettando il ritmo.
4. Scrive la "lista delle inquadrature" (shot list) nel codice o in un commento:
   - tempo;
   - piano e angolo;
   - movimento;
   - effetto;
   - suono.
5. Usa il kit (`frame`, `clearShot`, `twoShot`…) invece di coordinate a mano, quando il progetto è in Three.js. In 2D usa `Camera2D`. Se il progetto usa altri strumenti, applica le stesse regole con i suoi mezzi.
6. Fa il controllo (`inquadrature.md` §9): foglio di foto 1/s, occlusione, zone sicure, nessuna camera dentro i muri.
7. Corregge e solo dopo fa il render.
8. Alla fine scrive in 3 righe quali effetti e inquadrature ha usato e dove (secondi), così la persona può controllare.

## 7. Checklist finale di qualità

- [ ] Nel primo secondo succede qualcosa di forte (immagine + suono).
- [ ] Il soggetto si vede in ogni inquadratura: nessuna faccia coperta da oggetti, titoli o sottotitoli.
- [ ] Nessuna inquadratura uguale per più di 3 s. Piani e angoli variati.
- [ ] Regola dei 180° rispettata nei dialoghi.
- [ ] Ogni effetto forte è legato a un'azione o a una parola e ha il suo suono.
- [ ] Nessun effetto forte ripetuto 3 volte di fila.
- [ ] La voce si capisce sempre (effetti e musica sotto).
- [ ] Il finale chiude o lascia un mistero chiaro, senza pause morte.
- [ ] Rispettate tutte le regole del canale (stile, lingua, musica, durata, dove salvare i file).
