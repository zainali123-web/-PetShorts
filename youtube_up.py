"""YouTube upload with scheduled publishing, thumbnail and a small stats report."""
import json
import os
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


def service():
    info = json.loads(os.environ["YT_TOKEN_JSON"])
    creds = Credentials.from_authorized_user_info(info, SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(video_path, title, description, tags, publish_at=None, thumb_path=None):
    yt = service()
    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False}
    if publish_at:
        status["publishAt"] = publish_at
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:4900],
            "tags": tags,
            "categoryId": "15",  # Pets & Animals
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }
    media = MediaFileUpload(video_path, chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, tries = None, 0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st:
                print(f"Upload {int(st.progress() * 100)}%", flush=True)
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and tries < 6:
                tries += 1
                time.sleep(5 * tries)
                continue
            raise
    vid = resp["id"]
    print("Uploaded video id:", vid)
    if thumb_path and os.path.exists(thumb_path):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumb_path)).execute()
            print("Thumbnail set")
        except HttpError as e:
            print("Thumbnail not set (channel may need phone verification):", str(e)[:150])
    return vid


def recent_stats(limit=5):
    """Views/likes of the latest uploads, for the daily report."""
    try:
        yt = service()
        ch = yt.channels().list(part="contentDetails,statistics", mine=True).execute()["items"][0]
        uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        items = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=limit).execute()["items"]
        ids = [i["contentDetails"]["videoId"] for i in items]
        if not ids:
            return ch["statistics"], []
        vids = yt.videos().list(part="snippet,statistics,status", id=",".join(ids)).execute()["items"]
        rows = [{
            "id": v["id"], "title": v["snippet"]["title"],
            "privacy": v["status"]["privacyStatus"], "publishAt": v["status"].get("publishAt", ""),
            "views": v["statistics"].get("viewCount", "0"), "likes": v["statistics"].get("likeCount", "0"),
        } for v in vids]
        return ch["statistics"], rows
    except Exception as e:
        print("Stats unavailable:", str(e)[:150])
        return {}, []
