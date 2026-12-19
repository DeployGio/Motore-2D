---
name: idee-giro-del-mondo
description: Trova idee e scrive copioni "giro del mondo" e "vero o falso" per Mappamondo che fanno views. Usala ogni volta che scegli un tema o scrivi un copione Mappamondo.
---

# Idee e copioni che fanno views (Mappamondo)

Le regole del canale (orari, formato del copione, foto, pronuncia) restano quelle
del repo Mappamondo (che questa skill non modifica). Questa skill dice
**quale idea scegliere e come scriverla perché renda**. Per le animazioni:
skill `animazioni-giro-del-mondo`.

## 1. Parti dai numeri, non dal gusto
- Leggi `data/views.json` e `data/storico.json` di Mappamondo. Ordina i video per
  views, poi confronta i 5 migliori e i 5 peggiori: tema, primo verso, paesi, finale.
- Modelli al 19/12: "Gli animali più pericolosi di ogni paese" 22.800 views,
  "La razza di cane di ogni paese" 6.700. Finale con l'Italia ≈ 8.300 di media,
  senza ≈ 1.500. Gli elenchi telegrafici (raviolo, feste, case) 1.000-1.400.
- Concorrenti: `data/studio/` (dallo studio del motore). Usa la skill `yt-viral`:
  conta quante volte un video ha battuto la mediana del SUO canale, non le views
  assolute. Prendi la FORMULA dell'idea, mai titolo o grafica.

## 2. Il filtro dell'idea (deve passare tutti e 5)
1. **Si capisce dal titolo in 1 secondo** e tocca qualcosa che tutti conoscono
   (animali, cibo, soldi, leggi, paura, record, gesti, cose di casa).
2. **Emozione forte**: paura, schifo, "non ci credo", orgoglio, risata.
   "Pericoloso", "vietato", "strano", "il più..." battono "tipico" e "tradizionale".
3. **Ogni tappa ha un fatto "wow"** spiegabile in mezza frase e una foto che si
   capisce al volo. Se per 7 paesi non trovi 7 wow veri, cambia idea.
4. **Fa commentare**: lo spettatore vuole dire "e il mio paese?", "non è vero!",
   "da noi c'è di peggio".
5. **Finale Italia fortissimo**: la cosa italiana deve essere la più sorprendente
   o la più orgogliosa del video (es. casu marzu, Eraclea e i castelli di sabbia).

Idee che passano il filtro (al 19/12, da verificare prima di usarle):
la legge più assurda di ogni paese; l'animale più pericoloso parte 2;
il cibo più strano di ogni paese; la superstizione di ogni paese; il gesto
che è un insulto in ogni paese; quanti giorni di lavoro per un iPhone;
il record mondiale di ogni paese; il serpente più velenoso; la cosa vietata
ai turisti; la moneta/banconota più strana.

## 3. Come scrivere il copione (giro del mondo)
- **Gancio nei primi 2 secondi**: titolo detto + promessa ("...e l'ultima è in
  Italia"). Prima tappa = la più incredibile tra le non italiane.
- **Formula di ogni tappa**: "In <paese> <la cosa>, <perché è assurda in mezza
  frase>." Nome della cosa subito dopo il paese. Niente frasi telegrafiche.
- **Ritmo**: 7-10 tappe, 4-6 secondi l'una, difficoltà/stupore che sale.
- **Ripresa a metà** (rehook): "ma il più assurdo deve ancora arrivare".
- **Finale**: "E qui in Italia..." con la cosa migliore, poi una domanda vera per
  i commenti ("Quale ti ha sorpreso di più?"), mai "metti like".
- **Vero è vero**: ogni fatto su 2 fonti. Leggi assurde e record girano molto
  falsi su internet: se una fonte seria non lo conferma, togli la tappa.

## 4. Controllo finale (prima del montaggio)
Rileggi il copione con le skill `retention-script-writer` (gancio, ritmo, frasi
parlate) e `yt-package` (titolo + copertina insieme). Dai un voto 1-10 a
gancio, wow per tappa e finale Italia: sotto 8 in una delle tre, riscrivi.
