"""Trascrive con Whisper gli ultimi video della release "anteprime-nascoste" (16/12).

La sessione notturna non può scaricare Whisper (huggingface.co bloccato), GitHub Actions sì.
Per ogni video salva data/trascrizioni/<nome>.txt con: il testo del copione, quello che Whisper ha capito,
e i nomi stranieri (chiavi di data/pronuncia.json o del copione) che Whisper NON ha riconosciuto.
La notte dopo si leggono questi file e si corregge data/pronuncia.json.
Uso: python scripts/trascrivi.py [quanti]   (serve GITHUB_TOKEN e GITHUB_REPOSITORY)
"""
import difflib, json, os, re, sys, unicodedata
from pathlib import Path
import requests

ROOT = Path(__import__("os").environ.get("CANALE_DIR") or Path(__file__).resolve().parents[1])  # repo del canale
OUT = ROOT / "data" / "trascrizioni"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if not unicodedata.combining(c)))


def capito(nome: str, trascritto: str) -> bool:
    """Il nome (o qualcosa di molto simile) compare nella trascrizione?"""
    n, parole = norm(nome).split(), norm(trascritto).split()
    if not n:
        return True
    k = len(n)
    gruppi = [" ".join(parole[i:i + k]) for i in range(len(parole) - k + 1)]
    return bool(difflib.get_close_matches(" ".join(n), gruppi, n=1, cutoff=0.75))


def main() -> int:
    quanti = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    repo, tok = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    h = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
    # release in bozza: /releases/tags/ non la trova, va cercata nell'elenco
    rels = requests.get(f"https://api.github.com/repos/{repo}/releases?per_page=100", headers=h, timeout=60).json()
    rel = next((r for r in rels if r["tag_name"] == "anteprime-nascoste"), {})
    mp4 = sorted((a for a in rel.get("assets", []) if a["name"].endswith(".mp4")), key=lambda a: a["created_at"])[-quanti:]
    esec = json.loads((ROOT / "data/esecuzioni.json").read_text(encoding="utf-8"))
    pron = {k: v for k, v in json.loads((ROOT / "data/pronuncia.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    OUT.mkdir(parents=True, exist_ok=True)
    for a in mp4:
        stem = a["name"][:-4]
        dest = OUT / f"{stem}.txt"
        if dest.exists():
            continue
        r = requests.get(a["url"], headers={**h, "Accept": "application/octet-stream"}, timeout=600)
        Path("/tmp/v.mp4").write_bytes(r.content)
        # audio letto con ffmpeg (la lettura interna con PyAV si rompe con alcune versioni di av)
        import subprocess, numpy as np
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "/tmp/v.mp4", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        segs, _ = model.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0, language="it", beam_size=5)
        trascritto = " ".join(s.text.strip() for s in segs)
        # testo del copione: l'esecuzione con l'anteprima dello stesso nome
        testo = next((e.get("testo", "") for e in reversed(esec) if stem in (e.get("anteprima") or "")), "")
        nomi = [k for k in pron if norm(k).strip() and f" {norm(k).strip()} " in f" {norm(testo)} "]
        persi = [f"{k} (detto come '{pron[k]}')" for k in nomi if not capito(k, trascritto)]
        dest.write_text(f"# {stem}\n\n## Copione\n{testo}\n\n## Whisper ha capito\n{trascritto}\n\n"
                        f"## Nomi stranieri controllati ({len(nomi)})\n{', '.join(nomi) or '-'}\n\n"
                        f"## Da controllare (Whisper non li ha riconosciuti)\n" + ("\n".join(f"- {p}" for p in persi) or "- nessuno") + "\n",
                        encoding="utf-8")
        print(f"{stem}: {len(nomi)} nomi, {len(persi)} da controllare")
    return 0


if __name__ == "__main__":
    sys.exit(main())
