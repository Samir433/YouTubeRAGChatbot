# Claude.md

Project notes for contributors and coding assistants. Read this file and `README.md` before making architectural changes.

## Project

YouTube Chatbot indexes available YouTube captions and answers questions using relevant transcript passages. It is a local-development web application with two separate parts:

- `frontend/`: React, TypeScript, and Next.js App Router.
- `backend/`: Python and FastAPI, transcript retrieval, embeddings, FAISS search, and Hugging Face inference.

The former Streamlit application was replaced. Do not reintroduce Streamlit or put backend code in the frontend.

## Repository map

```text
backend/
  .env.example
  requirements.txt
  app/
    api/routes.py             FastAPI endpoints
    core/config.py            Reads backend/.env
    services/transcript.py    YouTube URL parsing and captions
    services/vector_store.py  Text splitting, embeddings, and FAISS
    services/video.py         Prepared-video cache
    services/qa.py            Transcript-grounded model answers
    schemas.py                Request and response validation
    main.py                   FastAPI app and CORS
  tests/
frontend/
  src/app/page.tsx            Main UI and API interactions
  src/app/globals.css         Responsive application styling
  src/app/layout.tsx          Metadata and root layout
README.md                     User setup and operation
Claude.md                     Contributor and assistant handoff
```

## Local setup

Use Python 3.10+ and Node.js LTS. The Python virtual environment is at the repository root.

1. Copy `backend\.env.example` to `backend\.env` and set `GEMINI_API_KEY` from Google AI Studio. `GEMINI_MODEL` defaults to `gemini-3.1-flash-lite`; availability and quotas can vary by account and region.
2. From the repository root, install the Python packages:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   ```

3. Run the backend in one terminal:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
   ```

4. Run the frontend in another terminal:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

Open `http://localhost:3000`. The FastAPI docs are at `http://localhost:8000/docs`.

The first video preparation downloads the sentence-transformer model. Hugging Face inference also requires internet access.

## Configuration and secrets

- Backend settings are loaded from `backend/.env`; keep this file local and never commit API keys or credentials.
- `backend/.env.example` is the tracked, safe template. Update it when adding a backend setting.
- Gemini generation sends retrieved transcript passages and the question to Google. Under the unpaid API tier, submitted data may be used to improve Google products and reviewed by humans; never send sensitive video content through this tier. See the [Gemini API terms](https://aistudio.google.com/docs/terms).
- `NEXT_PUBLIC_API_URL` may be set in `frontend/.env.local`; the default API URL is `http://localhost:8000`.
- `BACKEND_CORS_ORIGINS` is a comma-separated list; its default allows `http://localhost:3000`.
- The root `.gitignore` excludes virtual environments, dependency/build output, and `backend/.env`.
- Do not log or return API keys, model tokens, or other secrets.

## API contract

- `GET /health` returns `{"status":"ok"}`.
- `POST /api/videos` takes `{"url":"<YouTube URL>"}`. It validates the link, fetches English or Hindi captions, builds a retriever, and returns the video ID and indexed transcript character count.
- `POST /api/chat` takes `{"video_id":"<11-character ID>","question":"..."}` and returns `{"answer":"..."}`. Prepare the video before sending chat requests.

Prepared retrievers are held in a bounded, process-local cache of eight videos. Restarting the backend clears it; run a single API worker unless the cache is moved to shared storage.

## Engineering conventions

- Keep frontend and backend responsibilities separate. Use typed request/response schemas and return meaningful HTTP errors from the API.
- Keep model initialization lazy so the API can start without a configured inference token; report missing configuration when answering is requested.
- Keep answers constrained to transcript context. Avoid reporting unsupported facts as if the video stated them.
- Preserve accessible labels, keyboard submission (`Enter` to send, `Shift+Enter` for a newline), responsive layout, and visible API errors in the UI.
- Keep dependencies pinned in `backend/requirements.txt` and managed through `frontend/package.json` / `package-lock.json`.
- Update `README.md` and this file when setup, API contracts, environment variables, or project structure change.
- Never commit `.env` files, virtual environments, `node_modules`, or generated Next.js output.

## Validation

Run backend checks from `backend/`:

```powershell
..\.venv\Scripts\python.exe -m unittest discover -s tests
..\.venv\Scripts\python.exe -m pip check
```

Run frontend checks from `frontend/`:

```powershell
npm run lint
npm run build
```

When changing routes or CORS behavior, also verify the running API at `/health` and exercise the relevant HTTP request/response path.

## Collaboration

- The shared integration branch is `dev`. Put feature work on a topic branch based on `dev`, then merge through a pull request.
- Pull/rebase the latest `dev` before opening or updating a pull request. Coordinate overlapping edits with other contributors.
- Do not force-push shared branches or commit directly to the default branch.
- Keep commits focused and include the relevant validation results in the pull request.
