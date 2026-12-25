from fastapi import APIRouter, HTTPException, status

from app.schemas import ChatRequest, ChatResponse, VideoRequest, VideoResponse
from app.services.qa import (
    HuggingFaceInferenceError,
    MissingHuggingFaceConfiguration,
    run_qa,
)
from app.services.video import InvalidVideoUrl, TranscriptUnavailable, get_video_context

router = APIRouter(prefix="/api")


@router.post(
    "/videos",
    response_model=VideoResponse,
    status_code=status.HTTP_200_OK,
    summary="Prepare a YouTube video for questions",
)
def prepare_video(request: VideoRequest) -> VideoResponse:
    try:
        context = get_video_context(request.url)
    except InvalidVideoUrl as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error
    except TranscriptUnavailable as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return VideoResponse(
        video_id=context.video_id,
        video_url=f"https://www.youtube.com/watch?v={context.video_id}",
        transcript_chars=context.transcript_chars,
        message="Transcript ready. Ask a question about this video.",
    )


@router.post("/chat", response_model=ChatResponse, summary="Ask about a prepared video")
def chat(request: ChatRequest) -> ChatResponse:
    context = get_video_context(video_id=request.video_id)
    if context is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prepare this video before asking a question.",
        )

    try:
        answer = run_qa(context.retriever, request.question)
    except MissingHuggingFaceConfiguration as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except HuggingFaceInferenceError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error

    return ChatResponse(answer=answer)
