import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def extract_video_id(youtube_url: str) -> str | None:
    parsed = urlparse(youtube_url.strip())
    host = parsed.hostname.lower() if parsed.hostname else ""
    if host not in YOUTUBE_HOSTS:
        return None

    if host == "youtu.be":
        video_id = parsed.path.strip("/").split("/", maxsplit=1)[0]
    elif parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    else:
        match = re.fullmatch(r"/(?:embed|shorts|live)/([^/]+)", parsed.path)
        video_id = match.group(1) if match else ""

    return video_id if VIDEO_ID_PATTERN.fullmatch(video_id) else None


def fetch_transcript(video_id: str, languages: tuple[str, ...] = ("en", "hi")) -> str | None:
    api = YouTubeTranscriptApi()
    for language in languages:
        try:
            snippets = api.fetch(video_id, languages=[language])
        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
            continue
        return " ".join(snippet.text for snippet in snippets).strip()
    return None
