from collections import OrderedDict
from dataclasses import dataclass
from threading import RLock

from langchain_core.retrievers import BaseRetriever

from app.services.transcript import extract_video_id, fetch_transcript
from app.services.vector_store import build_retriever

MAX_CACHED_VIDEOS = 8
_cache: OrderedDict[str, "VideoContext"] = OrderedDict()
_cache_lock = RLock()


class InvalidVideoUrl(ValueError):
    pass


class TranscriptUnavailable(ValueError):
    pass


@dataclass(frozen=True)
class VideoContext:
    video_id: str
    transcript_chars: int
    retriever: BaseRetriever


def get_video_context(
    url: str | None = None,
    *,
    video_id: str | None = None,
) -> VideoContext | None:
    if video_id is None:
        video_id = extract_video_id(url or "")
        if video_id is None:
            raise InvalidVideoUrl(
                "Enter a valid YouTube watch, Shorts, embed, or youtu.be URL."
            )

    with _cache_lock:
        context = _cache.get(video_id)
        if context is not None:
            _cache.move_to_end(video_id)
            return context

    if url is None:
        return None

    transcript = fetch_transcript(video_id)
    if not transcript:
        raise TranscriptUnavailable(
            "No English or Hindi transcript is available for this video."
        )

    context = VideoContext(
        video_id=video_id,
        transcript_chars=len(transcript),
        retriever=build_retriever(transcript),
    )

    with _cache_lock:
        existing_context = _cache.get(video_id)
        if existing_context is not None:
            _cache.move_to_end(video_id)
            return existing_context
        _cache[video_id] = context
        if len(_cache) > MAX_CACHED_VIDEOS:
            _cache.popitem(last=False)

    return context
