# YouTube Chatbot

Ask questions about a YouTube video and get answers grounded in its transcript. The project has a Next.js web app and a separate FastAPI backend. Transcript retrieval, embeddings, and answer generation run through the backend.

## Features

- Responsive React and Next.js interface for preparing a video and chatting about it.
- Transcript retrieval for English and Hindi videos.
- Transcript chunking, Hugging Face sentence embeddings, and FAISS similarity search.
- Grounded question answering with Google's Gemini API.
- FastAPI validation, interactive API docs, and configurable local CORS.

## Requirements

- Python 3.10 or later (Python 3.12 is recommended).
- Node.js LTS and npm.
- Internet access for package/model downloads, YouTube transcripts, and Gemini API calls.
- A Google AI Studio API key. The default model is `gemini-3.1-flash-lite`; free-tier availability and quotas depend on account and region.

The first backend run downloads the sentence-transformer embedding model. This uses local CPU by default and needs additional disk space and memory; a GPU is optional.

The backend sends relevant transcript passages and the user's question to Google's Gemini API to generate an answer. Under Google's unpaid-service terms, submitted content may be used to improve Google products and may be reviewed. Do not use the free tier with sensitive, confidential, or personal video content. See [Google's Gemini API terms](https://aistudio.google.com/docs/terms) and [pricing](https://aistudio.google.com/docs/pricing).

## Setup

Run commands from the repository root in PowerShell.

### 1. Configure the backend

```powershell
Copy-Item backend\.env.example backend\.env
```

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey). Edit `backend\.env` and set:

```dotenv
GEMINI_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

The local `.env` is ignored by Git; do not commit credentials. Free-tier access is subject to Google's account, region, and quota limits; check Google AI Studio for current availability.

Create a Python environment and install backend dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Start the API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The API is available at <http://localhost:8000>; interactive documentation is at <http://localhost:8000/docs>.

### 2. Start the frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>. The frontend uses `http://localhost:8000` by default. To point it elsewhere, create `frontend\.env.local` with:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Use

1. Paste a YouTube video URL and prepare it.
2. Wait while the backend fetches the transcript and indexes it.
3. Ask a question in the chat. The backend sends relevant transcript sections to Gemini and returns the generated answer.

Supported URL formats include standard YouTube watch links, `youtu.be` links, Shorts, and embed links. Videos must have an English or Hindi transcript available.

## Project structure

```text
backend/
  app/
    api/                 HTTP routes
    core/                Environment-backed settings
    services/            Transcript, vector search, and answer generation
    main.py              FastAPI application
  .env.example           Safe local configuration template
  requirements.txt       Python dependencies
frontend/
  src/app/               Next.js app, page, and responsive styles
```

## API

- `GET /health` — API health check.
- `POST /api/videos` — prepare a YouTube video. Body: `{"url":"https://www.youtube.com/watch?v=..."}`.
- `POST /api/chat` — ask about a prepared video. Body: `{"video_id":"...","question":"..."}`.

Prepared transcript indexes are cached in backend process memory (up to eight videos). Restarting the backend clears that cache; run a single API worker when using this in-memory cache.

## Development checks

```powershell
cd backend
..\.venv\Scripts\python.exe -m unittest discover -s tests
..\.venv\Scripts\python.exe -m pip check
cd ..\frontend
npm run lint
npm run build
```
