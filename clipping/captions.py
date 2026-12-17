"""Sottotitoli animati in formato ASS (parola evidenziata + effetto pop)."""
from __future__ import annotations

from pathlib import Path


def _ts(t: float) -> str:
    t = max(t, 0)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(w: str) -> str:
    return w.replace("\\", "").replace("{", "(").replace("}", ")")


def build_ass(cfg: dict, words: list[dict], out: Path) -> Path:
    m = cfg["montaggio"]
    W, H = m["larghezza"], m["altezza"]
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{m['font']},{m['dimensione_font']},{m['colore_testo']},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    n = max(1, int(m["parole_per_riga"]))
    hi = m["colore_evidenziato"]
    pos = f"\\an5\\pos({W // 2},{int(H * 0.66)})"
    lines = []
    # gruppi di max n parole e max ~20 caratteri, così la riga non esce dallo schermo
    groups, cur = [], []
    for w in words:
        if cur and (len(cur) >= n or sum(len(x["word"]) + 1 for x in cur) + len(w["word"]) > 20):
            groups.append(cur)
            cur = []
        cur.append(w)
        if w["word"].rstrip("\"'»”)").endswith((".", ",", ":", ";", "?", "!", "…")):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for gi, group in enumerate(groups):
        g_end = group[-1]["end"]
        if gi + 1 < len(groups):
            g_end = min(groups[gi + 1][0]["start"], g_end + 0.4)
        for k, w in enumerate(group):
            start = w["start"]
            end = group[k + 1]["start"] if k + 1 < len(group) else g_end
            if end <= start:
                end = start + 0.05
            parts = []
            for j, other in enumerate(group):
                txt = _esc(other["word"].upper())
                if j == k:
                    parts.append(f"{{\\c{hi}\\fscx85\\fscy85\\t(0,90,\\fscx112\\fscy112)\\t(90,160,\\fscx100\\fscy100)}}{txt}{{\\r}}")
                else:
                    parts.append(txt)
            pop = "\\fad(40,0)" if k == 0 else ""
            lines.append(f"Dialogue: 0,{_ts(start)},{_ts(end)},Main,,0,0,0,,{{{pos}{pop}}}" + " ".join(parts))
    path = out / "sottotitoli.ass"
    path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return path
