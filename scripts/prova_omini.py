"""Prova a fotogrammi di un copione "omini" (0 crediti): tempi stimati dalle parole, render 1 fotogramma ogni 0,5 s,
foglio con un fotogramma per tappa in /tmp/omini-foglio.jpg.  Uso: python3 scripts/prova_omini.py COPIONE.json"""
import glob, json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("CANALE_DIR") or Path(__file__).resolve().parents[1])  # repo del canale
sys.path.insert(0, str(ROOT))
from clipping import remotion_render as rr  # noqa: E402

d = json.loads(Path(sys.argv[1]).read_text())["copione"]
rr.OMINI[0] = d.get("omini")
t, timed = 0.0, []
for s in d["scene"]:
    dur = max(1.6, len(s["testo"].split()) / 2.6)
    timed.append({**s, "start": round(t, 2), "end": round(t + dur, 2)})
    t += dur + 0.25
run = ROOT / "video/public/run/prova"
run.mkdir(parents=True, exist_ok=True)
segs, *_ = rr.build_segments(timed, run)
props = {"duration": round(t, 2), "audio": "", "theme": rr._theme(), "countries": "countries.json", "segments": segs, "captions": []}
Path("/tmp/omini-props.json").write_text(json.dumps(props, ensure_ascii=False))
browser = (glob.glob("/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell") or [None])[0]
shutil.rmtree("/tmp/omini-fr", ignore_errors=True)
cmd = ["npx", "remotion", "render", "src/index.ts", "Short", "/tmp/omini-fr", "--sequence", "--image-format=jpeg",
       "--every-nth-frame=15", "--scale=0.35", "--props=/tmp/omini-props.json", "--log=error"]
if browser:
    cmd.append(f"--browser-executable={browser}")
subprocess.run(cmd, cwd=ROOT / "video", check=True)
shutil.rmtree(run, ignore_errors=True)
from PIL import Image  # noqa: E402
files = sorted(glob.glob("/tmp/omini-fr/*.jpeg"), key=lambda f: int(re.findall(r"(\d+)\.jpeg", f)[0]))
nums = [15 * int(re.findall(r"(\d+)\.jpeg", f)[0]) for f in files]
picks = []
for s in segs:
    want = (s["start"] + min(2.2, (s["end"] - s["start"]) * 0.8)) * 30
    picks.append(files[min(range(len(nums)), key=lambda j: abs(nums[j] - want))])
ims = [Image.open(f) for f in picks]
w, h = ims[0].size
cols = 8
sheet = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save("/tmp/omini-foglio.jpg", quality=80)
print("Foglio: /tmp/omini-foglio.jpg")
