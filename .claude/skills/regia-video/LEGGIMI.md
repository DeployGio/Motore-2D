# Come installare la skill "regia-video" in un canale

## 1. Copiare la cartella (una volta per repo)

Si copia tutta la cartella `regia-video` nel repo del canale (sorgente: repo blox-serie, `.claude/skills/regia-video/`), in:

```
.claude/skills/regia-video/
```

Claude Code la trova da solo in ogni discussione su quel repo.

## 2. Aggiungere questa riga al CLAUDE.md del canale (una volta)

```
## Regia
Per la regia dei video (inquadrature, movimenti di camera, effetti, ritmo, suoni degli effetti) usa la skill
regia-video, adattata allo stile e all'idea di questo canale. Le regole di questo repo vincono sempre sulla skill.
La skill tocca solo la regia: non cambiare storia, voci, personaggi, musica o pubblicazione.
```

Per un canale calmo (mappe, spiegazioni) si può aggiungere: `Intensità regia: 1 (calma), niente effetti forti.`
Per un canale d'azione: `Intensità regia: 3 (azione).`

## 3. Usarla

Si scrive come sempre ("fai il video di domani"). Claude usa la skill da solo nella fase di regia e alla fine dice in
3 righe cosa ha usato. Per forzare qualcosa basta una frase: "qui niente effetti", "freeze frame quando esplode",
"solo inquadrature, niente effetti di tempo".

## Cosa c'è dentro

- `SKILL.md`: cosa fa la skill, i suoi limiti, come si usa.
- `reference/inquadrature.md`, `reference/effetti.md`, `reference/regia.md`: le tre guide.
- `esempi/inquadrature/`: 27 foto di esempio.
- `code/three/`: kit camera, effetti e tempo per Three.js.
- `code/remotion-2d/`: camera ed effetti per video 2D.
- `code/audio/`: esempio di effetti sonori sintetizzati.
- `code/esempi/`: catalogo delle inquadrature.
