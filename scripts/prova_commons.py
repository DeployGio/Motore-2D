"""Mostra cosa trova Wikimedia Commons per alcune ricerche (tipo, larghezza, licenza). Uso: python scripts/prova_commons.py "Macarons" "Mochi"."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import requests, sys
from clipping.animate import UA
import os, shlex
for q in (sys.argv[1:] or shlex.split(os.environ.get("Q", ""))):
    r=requests.get("https://commons.wikimedia.org/w/api.php",headers=UA,params={"action":"query","format":"json","generator":"search","gsrnamespace":6,"gsrsearch":q,"gsrlimit":12,"prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiurlwidth":1600},timeout=30)
    pages=r.json().get("query",{}).get("pages",{}).values()
    print("==",q,r.status_code,len(pages), "" if pages else r.text[:400])
    for p in sorted(pages,key=lambda p:p.get("index",99)):
        ii=(p.get("imageinfo") or [{}])[0]
        lic=(ii.get("extmetadata",{}).get("LicenseShortName",{}) or {}).get("value","")
        print("  ",p["title"][:60],ii.get("mime"),ii.get("width"),lic)
