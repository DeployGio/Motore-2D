---
name: suoni-video
description: Sceglie effetti sonori e canzone di un video breve e li mette al tempo giusto, con la libreria suoni/ del motore. Usala ogni volta che si scrive un copione o si monta, mixa o corregge un video, anche se nessuno nomina i suoni.
---

# Suoni e canzoni nei video

La libreria sta in `suoni/`: 320 effetti liberi (CC0, vanno bene per YouTube e TikTok, senza citare nessuno).
Ogni effetto ha il suo **punto di sincronia** nel catalogo: `suoni.py` lo fa cadere da solo sul tempo che gli dai.

```
python3 suoni/suoni.py cerca money coin        # cerca (parole in inglese)
python3 suoni/suoni.py lista pops              # una categoria
```
Usa solo nomi che escono da questi comandi. Le regole del canale vincono sempre su questa skill.

## 1. Effetti: quale suono per quale momento

| Sullo schermo | Suono | Dove cade |
|---|---|---|
| Camera che vola o taglio veloce | `whoosh-fast-*`, `whoosh-medium-*`, `whoosh-slow-*` (la durata segue il movimento) | momento più veloce |
| Panoramica a frusta, scritta che scivola | `swish-*`, `swipe-*` | metà del movimento |
| Foto, oggetto o scritta che compare | `pop-*`, `appear-*` | primo fotogramma in cui si vede |
| Qualcosa che cade, sbatte, arriva | `impact-light/medium/heavy-*` | fotogramma del contatto |
| Rivelazione, colpo di scena | `riser-1s/2s-*`, poi 0,3 s senza suoni, poi `boom-hit-*` o `cinematic-*` | la fine del riser sul silenzio |
| Cosa bella, magica, finale | `shimmer-*`, `notification-success-*` | quando appare |
| Errore, falso, fallimento | `notification-error-*`, `notification-failure-*` | sulla parola |
| Numero che sale, prezzo, soldi | `data-countup-*` + `data-number-land`, `money-*` | fine conteggio = numero fermo |
| Attesa, quiz | `time-clock`, `time-countdown` | tutta la pausa |
| Azione vera (porta, libro, telefono, forbici, acqua) | `mechanical-*`, `props-*`, `phone-*`, `foley-*` | sull'azione |
| Folla contenta, festa | `celebration-*` | sull'azione |
| Comico (salto, rimbalzo, sparizione) | `move-bounce`, `move-spring`, `appear-poof`, `transform-*` | sull'azione |

Regole:
1. **Il suono spiega l'immagine.** Se togliendolo non si perde niente, non metterlo.
2. **Mai due volte di fila lo stesso.** Alterna le varianti (piccolo, medio, bolla).
3. **Un suono forte alla volta**, e solo dove la voce tace. Massimo 2-3 colpi grossi in un video.
4. **Silenzio prima del colpo grosso** (0,3 s, anche la musica).
5. La voce resta sempre la più alta: pop 12-18 dB sotto, soffi 12-18 dB sotto, colpi 8-12 dB sotto.
6. Se nella libreria manca (animali, fuoco, vento, versi), si usa un suono fatto col codice o un suono vero con licenza libera. Mai un file preso da internet senza licenza scritta.

## 2. Canzone di sottofondo

- Si sceglie **per la storia**, prima di montare: allegra e veloce per curiosità ed elenchi; misteriosa per leggende e posti
  strani; calma per natura e cose tristi; buffa per storie comiche. Mai la stessa degli ultimi 2 video.
- Solo strumentale sotto la voce. Le parole cantate coprono il racconto.
- Si deve **sentire** anche sotto la voce: circa 12-16 dB sotto. Se sparisce quando si parla, è sbagliata quanto una troppo forte.
- Parte dal primo fotogramma, da un punto già pieno (niente intro lente), e sfuma nell'ultimo mezzo secondo.
- **Licenza**: CC0 o pubblico dominio va bene ovunque. Una canzone famosa montata nel video può far dare la monetizzazione
  all'autore o far togliere l'audio: si usa solo se Gio lo chiede, avvisandolo.

## 3. Canzoni di TikTok e YouTube (quelle di moda)

- **Non si possono aggiungere in automatico.** Buffer non ha accesso alla libreria musicale di TikTok e il caricamento di
  YouTube non ha un campo per la musica. Quello che si sente deve già essere nel video.
- A mano: su TikTok si aggiunge il suono nell'app prima di pubblicare (in Buffer: "Notify Me" al posto della pubblicazione automatica);
  su YouTube Studio da computer: Editor > Audio, solo con le tracce della Libreria audio.

## 4. Come si usa in ogni motore

**Motore 2D** (`Motore-2D`, Python + Remotion):
- atlante: con `montaggio.effetti_sonori: "libreria"` nel config del canale voli, arrivi, foto e domanda finale hanno già il suono.
  Il copione aggiunge solo i suoni a tema: `"suono": "<nome>"` in un elemento, **da 3 a 7 per video**, dove la cosa ha un suo suono.
- `montaggio.musica_presente: true`: la musica resta sentibile sotto la voce.
- canzone: campo `"musica"` del copione = parte del nome di un file in `music/` del canale. Non lasciarlo vuoto (esce a caso).
- video su misura: `{"frase": 3, "parola": "moneta", "suono": "money-coin-drop", "volume": 0.4}`.

**Motore 3D** (`Motore-3D`, Three.js): gli elenchi `effetti.json` accettano i nomi della libreria insieme ai vecchi. Nello script di mix:
```python
sys.path.insert(0, "<radice del repo>/suoni"); from suoni import da_cues
fx = da_cues(cues, DUR, FX)[:N]      # al posto del ciclo che riempie fx
```
Forza `g`: 0,4-0,6 per pop e soffi, 0,8-1 per i colpi.

## 5. Controllo prima di consegnare

- [ ] Ogni effetto cade sul fotogramma giusto (guarda i fotogrammi attorno al tempo).
- [ ] Nessun suono uguale due volte di fila; nessun colpo grosso sopra una parola.
- [ ] Musica scelta per la storia, diversa dagli ultimi 2 video, sentibile sotto la voce.
- [ ] Volume finale tra -14 e -16 LUFS, picco sotto -1 dB: `ffmpeg -i video.mp4 -af ebur128=peak=true -f null -`
- [ ] In fondo si scrive in 2 righe quali suoni e quale canzone si sono usati, e a che secondo.
