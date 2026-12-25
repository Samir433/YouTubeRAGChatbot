"use client";

import { type FormEvent, type KeyboardEvent, useState } from "react";

type Message = {
  role: "user" | "assistant";
  content: string;
};

type VideoResponse = {
  video_id: string;
  video_url: string;
  transcript_chars: number;
  message: string;
};

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(
  /\/$/,
  "",
);

const suggestedQuestions = [
  "What are the main points?",
  "Which examples does the speaker use?",
  "Summarize the conclusion.",
];

async function getErrorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    return `The request failed (${response.status}). Please try again.`;
  }
  return `The request failed (${response.status}). Please try again.`;
}

function BrandMark() {
  return (
    <svg
      className="brand-mark"
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
    >
      <rect x="1" y="1" width="30" height="30" rx="5" stroke="currentColor" />
      <path d="M7 8h5" stroke="currentColor" strokeLinecap="round" />
      <path d="m14 11 7 4.5-7 4.5V11Z" fill="#C6402D" />
      <path
        d="M7 23h18M7 26h11"
        stroke="currentColor"
        strokeLinecap="round"
        strokeWidth="1.25"
      />
    </svg>
  );
}

function ArrowIcon() {
  return (
    <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
      <path d="M4.2 10h11.6m-5-5 5 5-5 5" />
    </svg>
  );
}

function SendIcon() {
  return (
    <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
      <path d="m3.3 9.1 13.4-5-5 13.4-2.8-5.6-5.6-2.8Z" />
      <path d="m9 11.9 3.3-3.3" />
    </svg>
  );
}

export default function Home() {
  const [video, setVideo] = useState<VideoResponse | null>(null);
  const [videoUrl, setVideoUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [isPreparing, setIsPreparing] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState("");

  async function prepareVideo(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsPreparing(true);
    setMessages([]);
    setVideo(null);

    try {
      const response = await fetch(`${API_URL}/api/videos`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: videoUrl }),
      });
      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const preparedVideo: VideoResponse = await response.json();
      setVideo(preparedVideo);
      setMessages([
        {
          role: "assistant",
          content:
            "Transcript indexed. Ask about the video’s ideas, examples, or details.",
        },
      ]);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not prepare this video. Please try again.",
      );
    } finally {
      setIsPreparing(false);
    }
  }

  async function askQuestion(value: string) {
    const trimmedQuestion = value.trim();
    if (!video || !trimmedQuestion || isSending) {
      return;
    }

    setError("");
    setQuestion("");
    setMessages((current) => [...current, { role: "user", content: trimmedQuestion }]);
    setIsSending(true);

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          video_id: video.video_id,
          question: trimmedQuestion,
        }),
      });
      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const result: { answer: string } = await response.json();
      setMessages((current) => [
        ...current,
        { role: "assistant", content: result.answer },
      ]);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not get an answer. Please try again.",
      );
    } finally {
      setIsSending(false);
    }
  }

  function submitQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void askQuestion(question);
  }

  function onQuestionKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void askQuestion(question);
    }
  }

  function resetWorkspace() {
    setVideo(null);
    setVideoUrl("");
    setQuestion("");
    setMessages([]);
    setError("");
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a
          className="brand"
          href="#"
          onClick={resetWorkspace}
          aria-label="YouTube Chatbot home"
        >
          <BrandMark />
          <span className="brand-name">
            <strong>YouTube Chatbot</strong>
            <span>TRANSCRIPT SEARCH</span>
          </span>
        </a>

        <button className="new-chat-button" onClick={resetWorkspace} type="button">
          <span className="plus-icon" aria-hidden="true">+</span>
          New conversation
        </button>

        <div className="sidebar-section">
          <p className="sidebar-label">SESSION</p>
          {video ? (
            <div className="sidebar-video">
              <span className="sidebar-video-status" />
              <span className="sidebar-video-copy">
                <strong>Indexed video</strong>
                <small>{video.video_id}</small>
              </span>
            </div>
          ) : (
            <p className="sidebar-empty">No video indexed in this session.</p>
          )}
        </div>

        <div className="sidebar-bottom">
          <p className="sidebar-label">SOURCE</p>
          <p className="source-name">YouTube captions</p>
          <p className="source-detail">
            English and Hindi transcripts, when available.
          </p>
        </div>
      </aside>

      <section className="main-panel">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-divider">/</span>
            <strong>{video ? "Video session" : "New conversation"}</strong>
          </div>
          <span className="topbar-label">TRANSCRIPT Q&amp;A</span>
        </header>

        {!video ? (
          <div className="welcome-view">
            <div className="welcome-content">
              <div className="eyebrow">YOUTUBE <span>/</span> TRANSCRIPT SEARCH</div>
              <h1>Talk to the video.</h1>
              <p className="welcome-description">
                Index a video’s available captions, then ask about its ideas,
                examples, or details. Answers use the transcript as context.
              </p>

              <form className="video-form" onSubmit={prepareVideo}>
                <label htmlFor="video-url">YOUTUBE URL</label>
                <div className="url-input-wrap">
                  <input
                    id="video-url"
                    type="url"
                    placeholder="Paste a YouTube link"
                    value={videoUrl}
                    onChange={(event) => setVideoUrl(event.target.value)}
                    required
                    autoComplete="url"
                  />
                  <button
                    className="prepare-button"
                    type="submit"
                    disabled={isPreparing || !videoUrl.trim()}
                  >
                    {isPreparing ? (
                      <>
                        <span className="spinner" />
                        Indexing
                      </>
                    ) : (
                      <>
                        Index video <ArrowIcon />
                      </>
                    )}
                  </button>
                </div>
                <div className="form-meta">
                  <span>Supports standard links, Shorts, and youtu.be</span>
                  <span>English or Hindi captions required</span>
                </div>
                {error && <p className="error-message" role="alert">{error}</p>}
              </form>

              <div className="welcome-footer">
                <span className="welcome-footer-rule" />
                <p>
                  The transcript is split into sections and searched for each
                  question. The original video remains the source of truth.
                </p>
              </div>
            </div>
          </div>
        ) : (
          <div className="workspace-view">
            <div className="workspace-heading">
              <div>
                <div className="eyebrow">VIDEO SESSION <span>/</span> {video.video_id}</div>
                <h1>Transcript chat</h1>
                <p>Ask a question about the indexed captions.</p>
              </div>
              <button className="change-video-button" onClick={resetWorkspace} type="button">
                Change video
              </button>
            </div>

            <div className="workspace-grid">
              <section className="video-column" aria-label="Video preview">
                <div className="panel-title-row">
                  <div>
                    <span className="panel-kicker">SOURCE VIDEO</span>
                    <h2>{video.video_id}</h2>
                  </div>
                  <span className="ready-pill">INDEXED</span>
                </div>
                <div className="video-frame">
                  <iframe
                    src={`https://www.youtube-nocookie.com/embed/${encodeURIComponent(video.video_id)}?rel=0`}
                    title="YouTube video player"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                    referrerPolicy="strict-origin-when-cross-origin"
                    allowFullScreen
                  />
                </div>
                <div className="video-meta">
                  <BrandMark />
                  <div>
                    <strong>Transcript indexed</strong>
                    <span>
                      {video.transcript_chars.toLocaleString()} characters · English or Hindi
                    </span>
                  </div>
                  <a
                    className="open-video-link"
                    href={video.video_url}
                    target="_blank"
                    rel="noreferrer"
                    aria-label="Open video on YouTube"
                  >
                    ↗
                  </a>
                </div>
                <p className="source-note">
                  Answers are generated from relevant transcript sections. Check
                  the original video for full context.
                </p>
              </section>

              <section className="chat-panel" aria-label="Chat about the video">
                <div className="chat-header">
                  <div>
                    <span className="panel-kicker">QUESTIONS &amp; ANSWERS</span>
                    <h2>Ask about this video</h2>
                  </div>
                  <button
                    className="clear-chat-button"
                    type="button"
                    onClick={() =>
                      setMessages([
                        {
                          role: "assistant",
                          content:
                            "Transcript indexed. Ask about the video’s ideas, examples, or details.",
                        },
                      ])
                    }
                    aria-label="Clear conversation"
                    title="Clear conversation"
                  >
                    Clear
                  </button>
                </div>

                <div className="messages-area" aria-live="polite">
                  {messages.map((message, index) => (
                    <div className={`message-row ${message.role}`} key={`${index}-${message.role}`}>
                      {message.role === "assistant" && (
                        <span className="message-author">TRANSCRIPT ASSISTANT</span>
                      )}
                      <div className="message-bubble">
                        <p>{message.content}</p>
                      </div>
                    </div>
                  ))}
                  {isSending && (
                    <div className="message-row assistant">
                      <span className="message-author">TRANSCRIPT ASSISTANT</span>
                      <div className="message-bubble typing-bubble" aria-label="Generating answer">
                        <span /><span /><span />
                      </div>
                    </div>
                  )}
                  {messages.length === 1 && !isSending && (
                    <div className="suggestions">
                      <span className="suggestions-label">SUGGESTED QUESTIONS</span>
                      {suggestedQuestions.map((suggestion) => (
                        <button
                          className="suggestion-chip"
                          type="button"
                          key={suggestion}
                          onClick={() => void askQuestion(suggestion)}
                        >
                          {suggestion}
                          <span>↗</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="chat-composer-wrap">
                  {error && <p className="error-message chat-error" role="alert">{error}</p>}
                  <form className="chat-composer" onSubmit={submitQuestion}>
                    <textarea
                      aria-label="Ask about the video"
                      placeholder="Write a question…"
                      value={question}
                      maxLength={2000}
                      rows={2}
                      onChange={(event) => setQuestion(event.target.value)}
                      onKeyDown={onQuestionKeyDown}
                      disabled={isSending}
                    />
                    <div className="composer-footer">
                      <span>Enter to send <span className="composer-divider">·</span> Shift+Enter for a new line</span>
                      <button
                        className="send-button"
                        type="submit"
                        disabled={isSending || !question.trim()}
                        aria-label="Send question"
                      >
                        <SendIcon />
                      </button>
                    </div>
                  </form>
                  <p className="chat-disclaimer">
                    Answers can be incomplete. Use the video to verify important details.
                  </p>
                </div>
              </section>
            </div>
          </div>
        )}
      </section>
    </main>
  );
}
