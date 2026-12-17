"""Genera DASHBOARD.md: stato, connessioni, video, tempi e ragionamenti di Claude.

GitHub mostra il file già formattato: apri il repo e clicca DASHBOARD.md
(anche dall'app GitHub sul telefono).
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from statistics import mean
from zoneinfo import ZoneInfo

from .config import DATA, ROOT, load_config, read_rules


def _load(name: str) -> list:
    p = DATA / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def _ok(flag: bool) -> str:
    return "✅" if flag else "❌"


def _fmt_time(iso: str | None, tz: ZoneInfo) -> str:
    if not iso:
        return "—"
    if iso == "subito":
        return "subito"
    try:
        return datetime.fromisoformat(iso).astimezone(tz).strftime("%d/%m %H:%M")
    except ValueError:
        return iso


def _n(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def _cell(s: str) -> str:
    return str(s).replace("|", "/").replace("\n", " ")


def build() -> str:
    cfg = load_config()
    tz = ZoneInfo(cfg["video"]["fuso_orario"])
    runs = _load("esecuzioni.json")
    queue = _load("argomenti.json")
    now = datetime.now(tz).strftime("%d/%m/%Y %H:%M")
    has = lambda k: bool(os.environ.get(k))  # noqa: E731
    yt = has("YT_REFRESH_TOKEN") or (DATA / "yt_token.enc").exists()
    fonte = cfg.get("clip", {}).get("fonte", "pixabay")
    voce = cfg["voce"]["motore"]

    L = [f"# 📺 Dashboard Clipping", f"_Aggiornata: {now}_", ""]

    # ------------------------------------------------------------ stato
    L += ["## Stato", "",
          f"| | |", "|---|---|",
          f"| Interruttore | {'🟢 ACCESO' if cfg.get('attivo') else '🔴 SPENTO'} |",
          f"| Modalità | {'🧪 solo test (non carica)' if cfg.get('solo_test') else '🚀 pubblicazione automatica'} |",
          f"| Nicchia | {cfg['canale']['nicchia']} |",
          f"| Video al giorno | {cfg['video']['video_al_giorno']} — orari: {', '.join(cfg['video']['orari_pubblicazione'][:cfg['video']['video_al_giorno']])} |",
          f"| Voce | Edge, a rotazione: {', '.join(r['voce'].replace('it-IT-', '').replace('Neural', '') for r in cfg['voce'].get('rotazione', [])) or cfg['voce'].get('edge_voce', '')} |",
          f"| Argomenti in coda | {len(queue)} |", ""]

    # ------------------------------------------------------------ views vere
    vw = DATA / "views.json"
    v = json.loads(vw.read_text(encoding="utf-8")) if vw.exists() else {}
    L += ["## 📈 Views vere", ""]
    if v.get("video"):
        rows = v["video"]
        best = sorted(rows, key=lambda r: r["views"], reverse=True)[:3]
        L += [f"_Contatore pubblico di YouTube, letto il {_fmt_time(v.get('letto_il'), tz)}. "
              f"(Le statistiche di Analytics arrivano con 2-3 giorni di ritardo: non usate qui.)_", "",
              f"**{_n(v['totale_views'])} views** su {len(rows)} video · media {_n(v['totale_views'] // len(rows))} a video · "
              f"migliori: " + ", ".join(f"{_cell(r['titolo'])[:35]} ({_n(r['views'])})" for r in best), "",
              "| Uscito | Titolo | Durata | Views | Views/ora | Like | Link |", "|---|---|---|---|---|---|---|"]
        for r in rows[:30]:
            L.append(f"| {_fmt_time((r.get('uscito') or '').replace('Z', '+00:00'), tz)} | {_cell(r.get('titolo') or r['id'])} "
                     f"| {r.get('durata_s') or '—'} s | **{_n(r['views'])}** | {r.get('views_ora') or '—'} | {r.get('like', 0)} "
                     f"| [▶️](https://youtube.com/shorts/{r['id']}) |")
        L.append("")
    else:
        L += ["_Ancora nessuna lettura: arriva alla prossima pubblicazione._", ""]

    # ------------------------------------------------------------ connessioni
    L += ["## Connessioni", "",
          "| Servizio | A cosa serve | Stato |", "|---|---|---|",
          f"| Claude (Anthropic) | copioni, controllo fatti, analisi | {_ok(has('ANTHROPIC_API_KEY'))} |",
          f"| {fonte.capitalize()} | clip video gratuite | {_ok(has(fonte.upper() + '_API_KEY'))} |",
          "| Voce Edge | narrazione (gratis) | ✅ |",
          f"| YouTube | upload + statistiche | {_ok(yt and has('YT_CLIENT_SECRET'))} |",
          "| GitHub Actions | esecuzione giornaliera e settimanale | ✅ |", ""]

    # ------------------------------------------------------------ budget
    import calendar
    today = datetime.now(tz)
    month_key = today.strftime("%Y-%m")
    def in_month(iso: str) -> bool:
        try:
            return datetime.fromisoformat(iso).astimezone(tz).strftime("%Y-%m") == month_key
        except ValueError:
            return False
    extra = _load("costi_extra.json")
    month_runs = [r for r in runs if in_month(r["inizio"])]
    spent_videos = sum(r.get("claude", {}).get("costo_usd", 0) for r in month_runs)
    spent_extra = sum(e.get("costo_usd", 0) for e in extra if in_month(e["data"]))
    spent = spent_videos + spent_extra
    budget = cfg.get("budget", {}).get("mensile_usd", 100)
    left = budget - spent
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_left = days_in_month - today.day
    per_video = (spent_videos / len(month_runs)) if month_runs else 0.3
    forecast = spent + per_video * cfg["video"]["video_al_giorno"] * days_left + 0.5 * (days_left / 7)
    pct = 100 * spent / budget if budget else 0
    filled = min(20, round(pct / 5))
    bar = "🟩" * filled + "⬜" * (20 - filled)
    warn = pct >= cfg.get("budget", {}).get("avviso_percentuale", 80) or forecast > budget
    L += [f"## 💰 Spesa Claude di {today.strftime('%m/%Y')}", "",
          f"{bar} **{pct:.0f}%**", "",
          "| | |", "|---|---|",
          f"| Speso questo mese | **{spent:.2f} $** (video {spent_videos:.2f} $ + analisi {spent_extra:.2f} $) |",
          f"| Rimane dei {budget:.0f} $ | **{left:.2f} $** |",
          f"| Costo medio per video | {per_video:.2f} $ |",
          f"| Previsione a fine mese | {forecast:.2f} $ {'⚠️ oltre il budget!' if forecast > budget else '✅ dentro il budget'} |",
          f"| Video ancora possibili col budget | ~{int(left / per_video) if per_video else '—'} |", ""]
    if warn:
        L += ["> ⚠️ **Attenzione:** spesa vicina o oltre il budget. Riduci `video_al_giorno` o metti `controllo_fatti: false`.", ""]
    L += ["_Stima calcolata dai token usati (prezzi di listino). Il dato ufficiale è nella Console Anthropic → Usage._", ""]

    # ------------------------------------------------------------ numeri
    done = [r for r in runs if r.get("esito") == "caricato"]
    L += ["## In numeri", ""]
    if runs:
        cost = sum(r.get("claude", {}).get("costo_usd", 0) for r in runs)
        ok_runs = [r for r in runs if r.get("esito") in ("caricato", "generato (non caricato)")]
        L += ["| | |", "|---|---|",
              f"| Video caricati | {len(done)} |",
              f"| Esecuzioni totali | {len(runs)} (errori: {sum(r.get('esito') == 'errore' for r in runs)}, "
              f"scartati dal controllo fatti: {sum(r.get('esito', '').startswith('scartato') for r in runs)}) |",
              f"| Tempo medio per video | {mean(r['durata_totale_s'] for r in ok_runs) / 60:.1f} min |" if ok_runs else "| Tempo medio per video | — |",
              f"| Costo Claude stimato | {cost:.2f} $ totali — {cost / max(len(runs), 1):.2f} $ a video |", ""]
        if ok_runs:
            steps = ["copione", "voce", "sottotitoli", "clip", "montaggio", "upload"]
            L += ["**Tempo medio per fase (secondi)**", "",
                  "| " + " | ".join(steps) + " |", "|" + "---|" * len(steps),
                  "| " + " | ".join(
                      f"{mean([r['tempi_s'][s] for r in ok_runs if s in r.get('tempi_s', {})] or [0]):.0f}"
                      for s in steps) + " |", ""]
    else:
        L += ["_Nessuna esecuzione ancora._", ""]

    # ------------------------------------------------------------ ultimi video
    L += ["## Ultimi video", "",
          "| Data | Titolo | Formato | Durata | Esito | Uscita | Link |", "|---|---|---|---|---|---|---|"]
    for r in reversed(runs[-20:]):
        link = f"[▶️ guarda](https://youtube.com/shorts/{r['video_id']})" if r.get("video_id") else "—"
        L.append(f"| {_fmt_time(r['inizio'], tz)} | {_cell(r.get('titolo') or r['argomento'])} | {r.get('formato') or '—'} "
                 f"| {r.get('durata_video_s', '—')} s | {r['esito']} | {_fmt_time(r.get('pubblicazione'), tz)} | {link} |")
    L.append("")

    # ------------------------------------------------------------ dettaglio ultimo video
    if runs:
        r = runs[-1]
        L += ["## Dettaglio dell'ultimo video", "",
              f"**{r.get('titolo') or r['argomento']}**", "",
              f"- Argomento: {r['argomento']}",
              f"- Voce: {r.get('voce')} · Clip: {r.get('fonte_clip')} ({r.get('numero_clip', '—')} clip)",
              f"- Tempi: " + ", ".join(f"{k} {v}s" for k, v in r.get("tempi_s", {}).items()),
              f"- Claude: {r.get('claude', {}).get('chiamate', 0)} chiamate, "
              f"{r.get('claude', {}).get('ricerche_web', 0)} ricerche web, ~{r.get('claude', {}).get('costo_usd', 0):.2f} $", ""]
        qc = r.get("qualita")
        if qc:
            L += [f"### 🩺 Controllo qualità automatico: **{qc.get('voto_qualita')}/100**", "",
                  f"- Coerenza immagini: {qc.get('coerenza_media')}/100 (per scena: {', '.join(map(str, qc.get('coerenza_scene', [])))})",
                  f"- Voto copione: {qc.get('voto_copione')}/10 · Durata {qc.get('durata_s')}s · "
                  f"{qc.get('parole_al_secondo')} parole/s · Volume {qc.get('volume_lufs')} LUFS", ""]
            L += [f"- ⚠️ {p}" for p in qc.get("problemi", [])] or ["- ✅ Nessun problema trovato"]
            L += [""]
        if r.get("anteprima"):
            L += [f"![Anteprima scene]({r['anteprima']})", ""]
        if r.get("testo"):
            L += ["<details><summary>📝 Copione</summary>", "", r["testo"], "", "</details>", ""]
        if r.get("ricerche_clip"):
            L += ["<details><summary>🎬 Ricerche clip per scena</summary>", "",
                  *[f"{i + 1}. {q}" for i, q in enumerate(r["ricerche_clip"])], "", "</details>", ""]
        if r.get("correzioni_fatti"):
            L += ["<details><summary>🔎 Correzioni del controllo fatti</summary>", "",
                  *[f"- {c}" for c in r["correzioni_fatti"]], "", "</details>", ""]
        if r.get("errore"):
            L += [f"> ⚠️ Errore: `{_cell(r['errore'])[:400]}`", ""]

    # ------------------------------------------------------------ claude
    reports = sorted((DATA / "report").glob("*.md")) if (DATA / "report").exists() else []
    L += ["## 🧠 Cosa pensa Claude", "",
          "### Regole di stile attuali", "(usate per ogni copione; le riscrive ogni lunedì in base alle statistiche)", "",
          read_rules().strip(), ""]
    L += ["### Ultima analisi settimanale", ""]
    L += [reports[-1].read_text(encoding="utf-8").strip() if reports else "_Arriverà dopo i primi 5 video pubblicati._", ""]

    # ------------------------------------------------------------ coda
    L += ["## Prossimi argomenti", ""]
    L += [f"{i + 1}. {q['argomento']} _( {q.get('formato', '')} )_" for i, q in enumerate(queue[:10])] or ["_Coda vuota: verrà riempita alla prossima esecuzione._"]
    L += ["", "---", "Per fermare tutto: in `config.yaml` metti `attivo: false`."]
    return "\n".join(L) + "\n"


def main() -> None:
    md = build()
    (ROOT / "DASHBOARD.md").write_text(md, encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(md)


if __name__ == "__main__":
    main()
