# Regole del repo motore

## Regia dei video (skill regia-video)
Per la regia dei video (inquadrature, movimenti di camera, effetti, ritmo dei tagli, suoni degli effetti) usa la skill
`.claude/skills/regia-video`, adattata allo stile e all'idea di questo canale.
- Le regole di questo repo e delle altre skill di questo repo vincono sempre su regia-video.
- regia-video tocca solo la regia: non cambia storia, copione, voci, personaggi, musica, pubblicazione o workflow.
- Niente iniziative fuori dal compito (nuovi video, regole, file di configurazione) senza richiesta di Gio.
- Intensità regia: scegliere in base al canale del video (vedi canali.json). retention-playbook e le skill remotion-* restano valide: regia-video aggiunge inquadrature, effetti e controllo prima del render.

## Suoni e canzoni (skill suoni-video)
Ogni volta che si scrive un copione, si monta o si corregge un video si legge e si applica anche `.claude/skills/suoni-video`:
dice quale effetto (libreria `suoni/`) e quale canzone usare e a che secondo.

## Skill in più dal Motore 3D (Gio 27/12)
`.claude/skills/storia-vettoriale` e `.claude/skills/personaggi-toon` sono copiate dal Motore 3D: attrezzi in più
(disegni, personaggi, regia), da usare solo se servono al video. Non portano regole ai canali del Motore 2D.
