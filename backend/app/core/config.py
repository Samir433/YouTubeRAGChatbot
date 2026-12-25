import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")


class Settings:
    huggingfacehub_api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN", "").strip()
    huggingface_endpoint_url = os.getenv("HUGGINGFACE_ENDPOINT_URL", "").strip()
    embedding_model = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2",
    )
    cors_origins = [
        origin.strip()
        for origin in os.getenv(
            "BACKEND_CORS_ORIGINS",
            "http://localhost:3000",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
