"""Scambia il codice di autorizzazione Google con un refresh token e lo salva cifrato.

Eseguito dal workflow "Collega YouTube". Il token viene cifrato con una chiave derivata
da YT_CLIENT_SECRET (che sta solo nei Secrets) e salvato in data/yt_token.enc.
"""
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipping.secure import encrypt  # noqa: E402

raw = os.environ["AUTH_CODE"].strip()
# accetta sia il solo codice sia l'intero indirizzo copiato dalla barra
if "code=" in raw:
    raw = parse_qs(urlparse(raw if "://" in raw else "http://x/?" + raw.split("?", 1)[-1]).query)["code"][0]
code = unquote(raw)

r = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"],
    "client_secret": os.environ["YT_CLIENT_SECRET"],
    "code": code,
    "grant_type": "authorization_code",
    "redirect_uri": "http://localhost:8080",
}, timeout=30)
if r.status_code != 200:
    print("Errore da Google:", r.json().get("error"), "-", r.json().get("error_description"))
    print("Se dice invalid_grant: il codice è scaduto o già usato. Riapri il link di autorizzazione e riprova.")
    sys.exit(1)
token = r.json().get("refresh_token")
if not token:
    print("Google non ha restituito un refresh token: revoca l'accesso su myaccount.google.com/permissions e riprova.")
    sys.exit(1)
out = Path(__file__).resolve().parent.parent / "data" / "yt_token.enc"
out.write_text(encrypt(token, os.environ["YT_CLIENT_SECRET"]))
print("YouTube collegato correttamente. Token salvato cifrato.")
