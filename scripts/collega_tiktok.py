"""Collega TikTok (Gio 16/12): scambia il codice di autorizzazione con un refresh token e lo salva cifrato.

Senza codice stampa il link da aprire (accedi con l'account TikTok GIUSTO del canale, poi copia l'indirizzo
della pagina su cui arrivi: deploygio.github.io/clipping-info/?code=...).
"""
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipping import tiktok  # noqa: E402

raw = os.environ.get("AUTH_CODE", "").strip()
stato = Path(__file__).resolve().parent.parent.name.lower()
if not raw:
    # GitHub nasconde i secrets nei log (***): il client key va scritto in %XX così il link resta valido
    chiave = "".join(f"%{ord(c):02X}" for c in os.environ["TIKTOK_CLIENT_KEY"].strip())
    link = ("https://www.tiktok.com/v2/auth/authorize/?client_key=" + chiave
            + "&scope=" + quote(tiktok.SCOPES) + "&response_type=code&redirect_uri=" + quote(tiktok.REDIRECT, safe="")
            + "&state=" + stato)
    print("Apri questo link, accedi con l'account TikTok del canale e premi Autorizza:\n" + link)
    print("\nPoi rilancia 'Collega TikTok' incollando l'indirizzo della pagina su cui arrivi.")
    with open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a") as f:
        f.write(f"### Link per collegare TikTok\n\n[Apri e autorizza]({link})\n\nPoi rilancia il workflow incollando l'indirizzo della pagina su cui arrivi.\n")
    sys.exit(0)

if "code=" in raw:
    raw = parse_qs(urlparse(raw if "://" in raw else "http://x/?" + raw.split("?", 1)[-1]).query)["code"][0]
j = tiktok.scambia_codice(raw)
if "refresh_token" not in j:
    print("Errore da TikTok:", j.get("error"), "-", j.get("error_description"))
    print("Se dice invalid_grant: il codice è scaduto (dura pochi minuti) o già usato. Riapri il link e riprova.")
    sys.exit(1)
tiktok.salva_refresh(j["refresh_token"])
nome = tiktok.nome_account(j.get("access_token", ""))
msg = f"TikTok collegato all'account: **{nome}** (permessi: {j.get('scope')}). Token salvato cifrato."
print(msg)
with open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a") as f:
    f.write(f"### {msg}\n\nSe non è l'account giusto: esci da TikTok nel browser, rifai il link ed entra con l'altro account.\n")
