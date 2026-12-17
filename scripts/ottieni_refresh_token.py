"""Da eseguire UNA volta sul tuo computer per autorizzare il canale YouTube.

1. Scarica dal Google Cloud Console il file JSON del client OAuth ("App desktop")
   e salvalo accanto a questo script come client_secret.json
2. pip install google-auth-oauthlib
3. python scripts/ottieni_refresh_token.py
4. Si apre il browser: accedi con l'account del canale e accetta.
5. Copia i tre valori stampati nei Secrets del repo GitHub.
"""
import json
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

secret = Path(__file__).with_name("client_secret.json")
flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
info = json.loads(secret.read_text())
client = info.get("installed") or info.get("web")

print("\nCopia questi valori nei Secrets di GitHub:\n")
print("YT_CLIENT_ID     =", client["client_id"])
print("YT_CLIENT_SECRET =", client["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
