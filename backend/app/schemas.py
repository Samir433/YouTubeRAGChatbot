from pydantic import BaseModel, Field, field_validator


class VideoRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)

    @field_validator("url")
    @classmethod
    def trim_url(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A YouTube URL is required.")
        return value


class VideoResponse(BaseModel):
    video_id: str
    video_url: str
    transcript_chars: int
    message: str


class ChatRequest(BaseModel):
    video_id: str = Field(pattern=r"^[A-Za-z0-9_-]{11}$")
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def trim_question(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A question is required.")
        return value


class ChatResponse(BaseModel):
    answer: str
