"""Voce (Edge neurale, gratis, a rotazione) + tempi delle parole per i sottotitoli."""
from __future__ import annotations

import json
import re
import tempfile
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import soundfile as sf


SR = 24000
PAUSE = 0.18  # secondi di silenzio tra le scene
QUIZ = "⏱"  # nel copione: pausa col timer prima della risposta (Gio 15/12: "lascia il tempo di rispondere")
QUIZ_PAUSA = 1.6  # secondi di silenzio + orologio


def _senza_timer(text: str) -> str:
    return re.sub(r"\s*" + QUIZ + r"\s*", " ", text).strip()


def _inserisci_pause(audio: np.ndarray, words: list[dict], cuts: list[int],
                     pausa: float = QUIZ_PAUSA) -> tuple[np.ndarray, list[list[float]]]:
    """Silenzio di `pausa` s prima delle parole di indice in cuts; sposta i tempi delle parole dopo."""
    QUIZ_PAUSA = pausa  # noqa: N806 (Gio 19/12: durata per canale, voce.pausa_quiz)
    pauses, parts, last, shift = [], [], 0, 0.0
    ks = sorted(set(c for c in cuts if 0 < c < len(words)))
    at = [(words[k - 1]["end"] + words[k]["start"]) / 2 if words[k]["start"] > words[k - 1]["end"] else words[k]["start"] for k in ks]
    for k, cut in zip(ks, at):  # tempi calcolati prima di spostare le parole
        i = min(len(audio), max(last, int(cut * SR)))
        parts += [audio[last:i], np.zeros(int(QUIZ_PAUSA * SR), dtype=np.float32)]
        last = i
        a = i / SR + shift
        w0 = re.sub(r"[^\w]", "", str(words[k].get("word", "")).lower())
        verdetto = "vero" if w0.startswith("ver") else "falso" if w0.startswith("fals") else ""
        pauses.append([round(a, 3), round(a + QUIZ_PAUSA, 3), verdetto])  # vero/falso: velo verde/rosso + suono (Gio 15/12)
        shift += QUIZ_PAUSA
        for w in words[k:]:
            w["start"] += QUIZ_PAUSA
            w["end"] += QUIZ_PAUSA
    parts.append(audio[last:])
    return np.concatenate(parts), pauses

def _decode_mp3(data: bytes) -> np.ndarray:
    import subprocess
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1",
                        "-ar", str(SR), "pipe:1"], input=data, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def pick_voice(cfg: dict) -> str:
    """Gio (13/12): voci che si alternano da un video all'altro (voce.rotazione in config).
    Prende la voce successiva a quella dell'ultimo video (data/esecuzioni.json) e la mette in cfg["voce"]."""
    import json
    from .config import DATA
    v = cfg["voce"]
    rot = v.get("rotazione") or []
    if not rot:
        return v.get("edge_voce", "it-IT-DiegoNeural")
    last = None
    try:
        for r in reversed(json.loads((DATA / "esecuzioni.json").read_text(encoding="utf-8"))):
            if r.get("voce_edge"):
                last = r["voce_edge"]; break
    except Exception:
        pass
    names = [r["voce"] for r in rot]
    i = (names.index(last) + 1) % len(rot) if last in names else 0
    if cfg.get("_voce_copione") in names:
        i = names.index(cfg["_voce_copione"])
    v["edge_voce"] = rot[i]["voce"]
    v["edge_velocita"] = rot[i].get("velocita", "+5%")
    # Gio 16/12: "tempi giusti per il format": elenchi più rapidi, quiz e vero o falso al ritmo normale (le pause le fa ⏱)
    extra = int(cfg.get("_ritmo_extra") or 0)
    if extra:
        base = int(str(v["edge_velocita"]).replace("%", "") or 0)
        v["edge_velocita"] = f"{base + extra:+d}%"
    v["edge_tono"] = rot[i].get("tono", "+0Hz")
    return v["edge_voce"]


_ORD = ["", "primo", "secondo", "terzo", "quarto", "quinto", "sesto", "settimo", "ottavo", "nono", "decimo",
        "undicesimo", "dodicesimo", "tredicesimo", "quattordicesimo", "quindicesimo", "sedicesimo",
        "diciassettesimo", "diciottesimo", "diciannovesimo", "ventesimo"]
_ROMAN = {"I": 1, "V": 5, "X": 10}


def _roman(r: str) -> int:
    n = 0
    for a, b in zip(r, r[1:] + " "):
        v = _ROMAN[a]
        n += -v if b != " " and _ROMAN[b] > v else v
    return n


def speakable(text: str, extra: dict | None = None) -> str:
    """Gio 14/12: "errori di dizione". Il testo dei sottotitoli resta quello del copione; alla voce si passa
    una versione scritta come si pronuncia: nomi stranieri (data/pronuncia.json + campo copione "pronuncia"),
    numeri romani dopo un nome ("Gregorio XIII" -> "Gregorio tredicesimo"), sigle e simboli."""
    import json
    from .config import DATA
    words: dict = {}
    try:
        words.update(json.loads((DATA / "pronuncia.json").read_text(encoding="utf-8")))
    except Exception:
        pass
    words.update(extra or {})
    for k in sorted(words, key=len, reverse=True):
        if not k.startswith("_"):
            text = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", words[k], text)
    def _ord(m):
        n = _roman(m.group(2))
        return f"{m.group(1)} {_ORD[n]}" if 0 < n <= 20 else m.group(0)
    text = re.sub(r"\b([A-Z][a-zà-ù]+) (X{0,2}(?:IX|IV|V?I{0,3}))(?![\w])", _ord, text)
    for a, b in ((r"\ba\.C\.", "avanti Cristo"), (r"\bd\.C\.", "dopo Cristo"), (r"(\d)\s?%", r"\1 per cento"),
                 (r"(\d)\s?km\b", r"\1 chilometri"), (r"\bca\.", "circa"), (r"\bkm\b", "chilometri")):
        text = re.sub(a, b, text)
    return text


def pronuncia(cfg: dict, text: str) -> str:
    """Mappamondo (Gio 14/12: "devi perfezionare la pronuncia"): riscrive i nomi stranieri come li deve dire
    la voce italiana (data/pronuncia.json + campo "pronuncia" del copione). I sottotitoli restano quelli giusti."""
    import json
    import re
    from .config import DATA
    try:
        d = {k: v for k, v in json.loads((DATA / "pronuncia.json").read_text()).items() if not k.startswith("_")}
    except Exception:
        d = {}
    d.update(cfg.get("_pronuncia") or {})
    if "Multilingual" in cfg.get("voce", {}).get("edge_voce", ""):
        return text  # le voci multilingue dicono già bene i nomi stranieri: la grafia "all'italiana" le peggiorerebbe
    for k in sorted(d, key=len, reverse=True):  # prima le espressioni lunghe ("pastel de nata")
        text = re.sub(r"(?<![\wÀ-ÿ])" + re.escape(k) + r"(?![\wÀ-ÿ])", d[k], text, flags=re.IGNORECASE)
    return text


def _edge_scene(cfg: dict, text: str) -> np.ndarray:
    """Voci neurali Microsoft (gratis): naturali in italiano."""
    import edge_tts
    from .config import tipo
    v = cfg["voce"]
    # pronuncia: "atlante" (Mappamondo) nomi stranieri all'italiana; "omini" (storia) anche numeri romani, a.C., %, km
    text = pronuncia(cfg, text) if tipo(cfg) == "atlante" else speakable(text, cfg.get("_pronuncia"))
    com = edge_tts.Communicate(text, v.get("edge_voce", "it-IT-DiegoNeural"),
                               rate=v.get("edge_velocita", "+5%"), pitch=v.get("edge_tono", "+0Hz"))
    audio = b"".join(c["data"] for c in com.stream_sync() if c["type"] == "audio")
    return _decode_mp3(audio)


def _heard_words(cfg: dict, audio: Path) -> list[dict]:
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio), language=cfg["canale"]["lingua"], word_timestamps=True)
    return [{"w": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in s.words]


# ---------------------------------------------------------------- Gio 19/12: la voce si riascolta e corregge la pronuncia
def _simile(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _varianti(w: str) -> list[str]:
    """Modi di scrivere una parola perché la voce italiana la dica come si deve (nomi stranieri soprattutto)."""
    base = w.strip(".,;:!?«»\"'()")
    low = base.lower()
    regole = [("sch", "sc"), ("th", "t"), ("sh", "sc"), ("ph", "f"), ("w", "u"), ("y", "i"), ("j", "gi"), ("k", "c"),
              ("ck", "c"), ("ee", "i"), ("oo", "u"), ("ou", "au"), ("ae", "e"), ("ij", "ei"), ("tz", "z"), ("x", "cs")]
    out = []
    for a, b in regole:
        if a in low:
            out.append(low.replace(a, b))
    if len(base) > 5:  # spezzare le parole lunghe aiuta la voce a non mangiarsi le sillabe
        m = len(base) // 2
        out.append(f"{base[:m]}-{base[m:]}")
    out.append(base.upper() if len(base) <= 4 else base.capitalize())
    seen, res = set(), []
    for v in out:
        if v and v.lower() != low and v not in seen:
            seen.add(v)
            res.append(v)
    return res[:5]


def _controlla_pronuncia(cfg: dict, script: list[str], heard: list[dict], times: list) -> dict:
    """Parole del copione che Whisper non ha riconosciuto nella voce: per ognuna prova qualche scrittura diversa,
    la fa dire alla voce in una frasetta e tiene la prima che Whisper capisce. Restituisce {parola: come_dirla}."""
    voce = cfg.get("voce", {})
    if not voce.get("controllo_pronuncia"):
        return {}
    gia = cfg.get("_pronuncia") or {}
    sospette = []
    for i, w in enumerate(script):
        t = _tok(w)
        if times[i] is not None or len(t) < 4 or t.isdigit() or w in gia:
            continue
        vicino = [_tok(h["w"]) for h in heard]
        if any(_simile(t, h) >= 0.8 for h in vicino):
            continue  # sentita quasi uguale: va bene
        sospette.append(w.strip(".,;:!?«»\"'()"))
    sospette = list(dict.fromkeys(sospette))[: int(voce.get("controllo_max_parole", 6))]
    if not sospette:
        return {}
    print(f"Pronuncia da controllare: {sospette}")
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    fix = {}
    for w in sospette:
        for v in _varianti(w):
            prova = dict(cfg, _pronuncia={**gia, w: v})
            try:
                audio = _edge_scene(prova, f"Ecco {w}, appunto.")
            except Exception:
                break
            tmp = Path(tempfile.gettempdir()) / "prova_pronuncia.wav"
            sf.write(tmp, audio, SR)
            segs, _ = model.transcribe(str(tmp), language=cfg["canale"]["lingua"])
            sentito = " ".join(_tok(x) for s in segs for x in s.text.split())
            if any(_simile(_tok(w), x) >= 0.8 for x in sentito.split()):
                fix[w] = v
                print(f"Pronuncia corretta: {w} -> {v}")
                break
        else:
            print(f"Pronuncia: nessuna variante capita per {w} (resta com'è)")
    return fix


def _synthesize_continuous(cfg: dict, scenes: list[dict], out: Path, _giro: int = 0) -> tuple[Path, list[dict]]:
    """Voce letta tutta di fila (intonazione naturale, niente pause artificiali tra le frasi).
    I confini delle scene si ricavano poi dai tempi delle parole sentite da Whisper."""
    full = " ".join(_senza_timer(s["testo"]) for s in scenes)
    audio = _edge_scene(cfg, full)
    path = out / "voce.wav"
    sf.write(path, audio, SR)
    total = len(audio) / SR
    heard = _heard_words(cfg, path)
    script, owner, cuts = [], [], []
    for i, s in enumerate(scenes):
        for w in s["testo"].replace(QUIZ, f" {QUIZ} ").split():
            if w == QUIZ:
                cuts.append(len(script))
                continue
            script.append(w)
            owner.append(i)
    times: list = [None] * len(script)
    sm = SequenceMatcher(None, [_tok(w) for w in script], [_tok(h["w"]) for h in heard], autojunk=False)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            times[a + k] = (heard[b + k]["start"], heard[b + k]["end"])
    if _giro == 0:
        fix = _controlla_pronuncia(cfg, script, heard, times)
        if fix:  # rifà la voce con le parole corrette e le ricorda per i prossimi video (data/pronuncia.json del canale)
            cfg["_pronuncia"] = {**(cfg.get("_pronuncia") or {}), **fix}
            try:
                from .config import DATA
                pj = DATA / "pronuncia.json"
                d = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else {}
                d.update({k: v for k, v in fix.items() if k not in d})
                pj.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            except Exception as e:
                print(f"Pronuncia non salvata: {e}")
            return _synthesize_continuous(cfg, scenes, out, _giro=1)
    words = _fill_gaps(script, times, 0.0, total)
    pauses = []
    if cuts:
        # Gio 19/12 (Mappamondo): "dai il tempo di indovinare" -> voce.pausa_quiz nel config del canale (assente = 1.6 s)
        audio, pauses = _inserisci_pause(audio, words, cuts, float(cfg["voce"].get("pausa_quiz") or QUIZ_PAUSA))
        sf.write(path, audio, SR)
        total = len(audio) / SR
        print(f"Pause quiz col timer: {pauses}")
    timed = []
    for i, s in enumerate(scenes):
        ws = [w for w, o in zip(words, owner) if o == i]
        timed.append({**s, "testo": _senza_timer(s["testo"]), "start": ws[0]["start"] if ws else 0.0, "end": ws[-1]["end"] if ws else 0.0})
        tm = [p for p in pauses if ws and ws[0]["start"] - 0.01 <= p[0] <= ws[-1]["end"]]
        if tm:
            timed[-1]["timer"] = tm
    # le scene si toccano: ogni scena inizia dove finisce la precedente (niente buchi)
    timed[0]["start"] = 0.0
    for a, b in zip(timed, timed[1:]):
        mid = (a["end"] + b["start"]) / 2
        a["end"], b["start"] = mid, mid
    timed[-1]["end"] = total
    return path, timed


def synthesize(cfg: dict, scenes: list[dict], out: Path) -> tuple[Path, list[dict]]:
    """Crea voce.wav e restituisce le scene con start/end in secondi."""
    if cfg["voce"].get("continua", True):
        try:
            return _synthesize_continuous(cfg, scenes, out)
        except Exception as e:
            print(f"Voce continua non riuscita ({e}): uso la voce frase per frase")
    chunks, timed, t = [], [], 0.0
    silence = np.zeros(int(float(cfg["voce"].get("pausa_frasi", PAUSE)) * SR), dtype=np.float32)
    for i, scene in enumerate(scenes):
        audio = _edge_scene(cfg, _senza_timer(scene["testo"]))
        dur = len(audio) / SR
        timed.append({**scene, "testo": _senza_timer(scene["testo"]), "start": t, "end": t + dur})
        chunks += [audio, silence]
        t += dur + len(silence) / SR
    path = out / "voce.wav"
    sf.write(path, np.concatenate(chunks), SR)
    return path, timed


# ---------------------------------------------------------------- word timestamps

def _tok(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


def word_timestamps(cfg: dict, audio: Path, scenes: list[dict]) -> list[dict]:
    """Tempi parola-per-parola: Whisper ascolta l'audio, il testo resta quello del copione."""
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio), language=cfg["canale"]["lingua"], word_timestamps=True)
    heard = [{"w": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in s.words]

    words: list[dict] = []
    for scene in scenes:
        script_words = scene["testo"].split()
        window = [h for h in heard if scene["start"] - 0.1 <= (h["start"] + h["end"]) / 2 <= scene["end"] + 0.1]
        times: list[tuple[float, float] | None] = [None] * len(script_words)
        sm = SequenceMatcher(None, [_tok(w) for w in script_words], [_tok(h["w"]) for h in window], autojunk=False)
        for a, b, size in sm.get_matching_blocks():
            for k in range(size):
                times[a + k] = (window[b + k]["start"], window[b + k]["end"])
        words += _fill_gaps(script_words, times, scene["start"], scene["end"])
    return words


def _fill_gaps(ws: list[str], times: list, s0: float, s1: float) -> list[dict]:
    """Le parole non riconosciute ricevono un tempo interpolato in base alla lunghezza."""
    out, i, n = [], 0, len(ws)
    while i < n:
        if times[i] is not None:
            out.append({"word": ws[i], "start": times[i][0], "end": times[i][1]})
            i += 1
            continue
        j = i
        while j < n and times[j] is None:
            j += 1
        left = out[-1]["end"] if out else s0
        right = times[j][0] if j < n else s1
        span = max(right - left, 0.05 * (j - i))
        total = sum(len(w) for w in ws[i:j]) or 1
        t = left
        for k in range(i, j):
            d = span * len(ws[k]) / total
            out.append({"word": ws[k], "start": t, "end": t + d})
            t += d
        i = j
    return out
