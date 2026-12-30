# Motore

Motore open source per montare YouTube Shorts animati in italiano: voce neurale gratuita (Edge TTS), sottotitoli
parola per parola, immagini da Wikimedia Commons, animazioni React con [Remotion](https://www.remotion.dev/)
(globo 3D, mappe, omini), effetti sonori generati, copertine e controllo qualità.

Il codice sta qui. Ogni canale ha il suo repo con `config.yaml`, `data/` (copioni, regole, storico) e `music/`.

## Come si usa

```bash
pip install -r requirements.txt
(cd video && npm ci && npx remotion browser ensure)
CANALE_DIR=/percorso/repo-del-canale python -m clipping.main --no-upload          # monta i copioni pronti
CANALE_DIR=/percorso/repo-del-canale python3 scripts/valida_copione.py data/copioni_pronti/*.json
```

`canale.motore` nel `config.yaml` sceglie il format: `atlante` (giro del mondo sul globo) oppure `omini`
(storie raccontate con gli omini). Il workflow **Monta i video** monta i canali elencati in `canali.json`
che hanno `dove_montare: "motore"` nel loro config, e mette i video nella release in bozza `in-uscita-nascosti` del canale.
La pubblicazione la fa il repo del canale.

## Migliorare il motore

Si aggiungono capacità, non si cambia quello che c'è: vedi [docs/regole-motore.md](docs/regole-motore.md).

## Chi fa i video

Ogni canale ha la sua attività programmata: una sessione per ogni video, che segue il `docs/claude-qui.md` del repo del
canale. La notte unica e il giro di miglioramento sono spenti dal 28/12. Per un canale nuovo si aggiunge a `canali.json`.
