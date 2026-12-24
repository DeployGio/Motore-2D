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

## La notte unica (Gio 18/12)

Ogni notte **una sola sessione Claude** (compito programmato "Notte unica: copioni di tutti i canali", 01:44 Zurigo)
scrive i copioni per **tutti i canali elencati in `canali.json`**, uno dopo l'altro, ognuno seguendo le regole del suo
repo (`docs/claude-qui.md`). Per un canale nuovo basta aggiungerlo a `canali.json`: monta e notte lo prendono da soli.
Un canale con `"notte": false` viene montato ma la notte lo salta (per esempio se ha ancora un suo compito notturno).

**Giro di miglioramento (ogni 3 giorni, dentro la notte unica):** guarda i nostri numeri e gli Short più visti dei
canali simili (workflow "Studia i concorrenti", 0 crediti) e fa un solo cambio per canale più al massimo un attrezzo
nuovo nel motore. Regole in `docs/giro-miglioramento.md`, ogni quanto in `giro.json`.

