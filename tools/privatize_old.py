"""Kanaldaki TÜM mevcut videoları 'private' yapar (silmez). Önce token scope'unu yazar."""
import os, json, urllib.request, urllib.parse
def req(url, data=None, method=None, tok=None):
    h = {"Authorization": f"Bearer {tok}"} if tok else {}
    if isinstance(data, dict):
        data = json.dumps(data).encode(); h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(r) as f: return json.loads(f.read())
tok = req("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["CID"], "client_secret": os.environ["CS"],
    "refresh_token": os.environ["RT"], "grant_type": "refresh_token"}).encode())["access_token"]
scope = req("https://oauth2.googleapis.com/tokeninfo?access_token=" + tok).get("scope", "")
print("SCOPE:", scope)
if "youtube.force-ssl" not in scope and "auth/youtube " not in scope + " ":
    raise SystemExit("İzin yetmiyor: Studio'dan elle gizli yapılmalı")
ch = req("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,snippet&mine=true", tok=tok)["items"][0]
print("KANAL:", ch["snippet"]["title"])
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]; ids, pt = [], ""
while True:
    r = req(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={up}&pageToken={pt}", tok=tok)
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]; pt = r.get("nextPageToken")
    if not pt: break
print("VIDEO SAYISI:", len(ids))
if os.environ.get("DRY") == "1": raise SystemExit(0)
n = 0; MAX = int(os.environ.get("MAX", "100"))
for i in range(0, len(ids), 50):
    for v in req("https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id=" + ",".join(ids[i:i+50]), tok=tok)["items"]:
        if v["status"]["privacyStatus"] == "private": continue
        if n >= MAX: break
        if v["snippet"]["publishedAt"] >= "2026-12-13T13:00": continue
        v.pop("snippet")
        st = v["status"]; st["privacyStatus"] = "private"
        req("https://www.googleapis.com/youtube/v3/videos?part=status", {"id": v["id"], "status": st}, "PUT", tok)
        n += 1
print("GİZLİ YAPILAN:", n)
