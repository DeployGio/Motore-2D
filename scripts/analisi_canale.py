"""Analisi veloce del canale (Gio 15/12: "perché su YouTube pochi views?"). Stampa per ogni video:
visualizzazioni pubbliche (Data API) e, se l'API Analytics è attiva, % vista, durata media, iscritti,
più le sorgenti di traffico del canale. Gira su Actions (workflow "Analisi canale")."""
import sys
from datetime import date, timedelta
sys.path.insert(0, ".")
from googleapiclient.discovery import build
from clipping.youtube import credentials

cr = credentials()
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
ch = yt.channels().list(part="snippet,statistics,contentDetails,status", mine=True).execute()["items"][0]
print("CANALE", ch["snippet"]["title"], ch["statistics"], "creato", ch["snippet"].get("publishedAt"), ch.get("status", {}))
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
items = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50).execute().get("items", [])
ids = [i["contentDetails"]["videoId"] for i in items]
vids = yt.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(ids)).execute().get("items", [])
for v in vids:
    s = v["statistics"]
    print(f"VIDEO {v['id']} | {v['snippet']['publishedAt'][:16]} | {v['contentDetails']['duration']} | views {s.get('viewCount')} "
          f"| like {s.get('likeCount')} | comm {s.get('commentCount')} | {v['status'].get('privacyStatus')} "
          f"| madeForKids {v['status'].get('madeForKids')} | {v['snippet']['title']}")
try:
    ya = build("youtubeAnalytics", "v2", credentials=cr, cache_discovery=False)
    end, start = date.today().isoformat(), (date.today() - timedelta(days=7)).isoformat()
    r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=end, dimensions="video",
                           metrics="views,averageViewDuration,averageViewPercentage,likes,subscribersGained,shares",
                           filters="video==" + ",".join(ids)).execute()
    print("ANALYTICS per video:", [c["name"] for c in r.get("columnHeaders", [])])
    for row in r.get("rows", []):
        print("  ", row)
    r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=end, dimensions="insightTrafficSourceType",
                           metrics="views").execute()
    print("TRAFFICO:", r.get("rows"))
    r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=end, dimensions="country", metrics="views",
                           sort="-views", maxResults=10).execute()
    print("PAESI:", r.get("rows"))
except Exception as e:
    print("ANALYTICS non disponibile:", str(e)[-700:])
