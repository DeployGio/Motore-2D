"""Montaggio 9:16 con ffmpeg: clip, voce, musica con ducking, sottotitoli bruciati."""
from __future__ import annotations

import random
import subprocess
from pathlib import Path

import soundfile as sf

from .config import FONTS, MUSIC


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg fallito:\n{' '.join(cmd)}\n{r.stderr[-3000:]}")


def _segment(cfg: dict, seg: dict, out: Path, idx: int) -> Path:
    m = cfg["montaggio"]
    W, H, fps = m["larghezza"], m["altezza"], m["fps"]
    d = seg["duration"]
    clip_len = float(seg.get("clip_len") or d)
    offset = random.uniform(0, max(clip_len - d - 0.2, 0)) if clip_len > d + 0.5 else 0
    # copre il 9:16 tagliando al centro, poi zoom lento e costante (effetto "Ken Burns" leggero)
    zoom_end = float(m.get("zoom_finale", 1.08)) if m.get("zoom_lento", True) else 1.0
    z = f"(1+{zoom_end - 1:.3f}*t/{d:.3f})"
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,"
          f"crop={W}:{H},fps={fps},setsar=1,format=yuv420p")
    path = out / f"seg_{idx:03d}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if clip_len < d:
        cmd += ["-stream_loop", "-1"]
    cmd += ["-ss", f"{offset:.2f}", "-i", str(seg["path"]), "-t", f"{d:.3f}", "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", str(path)]
    _run(cmd)
    return path


WANTED = [""]  # musica scelta dal copione (campo "musica" = parte del nome del file), impostata da main


def _pick_music() -> Path | None:
    tracks = [p for p in MUSIC.glob("*") if p.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg"}]
    want = [p for p in tracks if WANTED[0] and WANTED[0].lower() in p.name.lower()]
    if want:
        print(f"Musica scelta dal copione: {want[0].name}")
        return want[0]
    return random.choice(tracks) if tracks else None


TRANSITIONS = ["fade", "fade", "smoothleft", "smoothup", "fade", "zoomin"]
XF = 0.35  # durata delle dissolvenze tra le scene (secondi)


def _join_with_transitions(cfg: dict, segments: list[dict], out: Path) -> Path:
    """Unisce i segmenti con dissolvenze morbide: ogni segmento (tranne l'ultimo) viene
    allungato di XF secondi, così la durata totale e la sincronia con la voce non cambiano."""
    longer = [dict(s, duration=s["duration"] + (XF if i < len(segments) - 1 else XF / 2))
              for i, s in enumerate(segments)]
    parts = [_segment(cfg, s, out, i) for i, s in enumerate(longer)]
    joined = out / "joined.mp4"
    if len(parts) == 1:
        return parts[0]
    rnd = random.Random(len(parts))
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in parts:
        cmd += ["-i", str(p)]
    chain, prev, offset = [], "[0:v]", 0.0
    for k in range(1, len(parts)):
        offset += segments[k - 1]["duration"]
        tr = rnd.choice(TRANSITIONS)
        label = f"[x{k}]"
        chain.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={XF}:offset={offset - XF / 2:.3f}{label}")
        prev = label
    cmd += ["-filter_complex", ";".join(chain), "-map", prev, "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "18", "-pix_fmt", "yuv420p", str(joined)]
    _run(cmd)
    return joined


def render(cfg: dict, segments: list[dict], voice: Path, ass: Path, out: Path, sfx: Path | None = None) -> Path:
    if cfg["montaggio"].get("transizioni", True):
        joined = _join_with_transitions(cfg, segments, out)
    else:
        parts = [_segment(cfg, s, out, i) for i, s in enumerate(segments)]
        concat_list = out / "concat.txt"
        concat_list.write_text("".join(f"file '{p.name}'\n" for p in parts))
        joined = out / "joined.mp4"
        _run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list),
              "-c", "copy", str(joined)])

    voice_len = sf.info(str(voice)).duration
    total = voice_len + 0.6
    music = _pick_music()
    vol = cfg["montaggio"]["volume_musica"]
    ass_arg = str(ass).replace(":", r"\:").replace("'", r"\'")
    fonts_arg = str(FONTS).replace(":", r"\:")
    vfilter = f"[0:v]subtitles='{ass_arg}':fontsdir='{fonts_arg}'[v]"

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-i", str(voice)]
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        afilter = (f"[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=7,apad[voice];[voice]asplit=2[vmix][vkey];"
                   f"[2:a]aresample=48000,loudnorm=I=-20,volume={vol * 4:.2f},afade=t=in:d=0.8[mus];"
                   f"[mus][vkey]sidechaincompress=threshold=0.015:ratio=12:attack=15:release=350:makeup=1[duck];"
                   f"[vmix][duck]amix=inputs=2:duration=first:normalize=0,"
                   f"afade=t=out:st={total - 0.6:.2f}:d=0.6[a]")
    else:
        afilter = "[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=7,apad[a]"
    if sfx:  # effetti sonori sotto la voce, mixati alla fine
        idx = 3 if music else 2
        cmd += ["-i", str(sfx)]
        afilter = afilter[:-3] + "[pre]"  # entrambe le catene finiscono con [a]
        afilter += f";[{idx}:a]aresample=48000,volume=0.55[fx];[pre][fx]amix=inputs=2:duration=first:normalize=0[a]"
    final = out / "video.mp4"
    cmd += ["-filter_complex", f"{vfilter};{afilter}", "-map", "[v]", "-map", "[a]",
            "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)]
    _run(cmd)
    return final


def mix_audio(cfg: dict, voice: Path, out: Path, sfx: Path | None = None, coda: float = 0.0) -> tuple[Path, float]:
    """Solo audio: voce + musica con ducking + effetti sonori, in un unico file (per Remotion).
    coda = secondi in più dopo la voce (riavvolgimento finale)."""
    total = sf.info(str(voice)).duration + 0.6 + coda
    music = _pick_music()
    vol = cfg["montaggio"]["volume_musica"]
    # musica_presente (attrezzo, spento di default): sotto la voce la musica scende piano e resta sentibile, invece di sparire
    duck = "threshold=0.05:ratio=1.6:attack=40:release=500" if cfg["montaggio"].get("musica_presente") else "threshold=0.015:ratio=12:attack=15:release=350"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice)]
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        af = (f"[0:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=7,apad[voice];[voice]asplit=2[vmix][vkey];"
              f"[1:a]aresample=48000,loudnorm=I=-20,volume={vol * 4:.2f},afade=t=in:d=0.8[mus];"
              f"[mus][vkey]sidechaincompress={duck}:makeup=1[duck];"
              f"[vmix][duck]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total - 0.6:.2f}:d=0.6[a]")
    else:
        af = "[0:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=7,apad[a]"
    if sfx:
        cmd += ["-i", str(sfx)]
        af = af[:-3] + "[pre]" + f";[{2 if music else 1}:a]aresample=48000,volume=0.55[fx];[pre][fx]amix=inputs=2:duration=first:normalize=0[a]"
    path = out / "audio.wav"
    cmd += ["-filter_complex", af, "-map", "[a]", "-t", f"{total:.2f}", "-ar", "48000", str(path)]
    _run(cmd)
    return path, total
