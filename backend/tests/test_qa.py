import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.core.config import settings
from app.services.qa import (
    GeminiInferenceError,
    MissingGeminiApiKey,
    _get_client,
    run_qa,
)


class Retriever:
    def invoke(self, question: str) -> list[SimpleNamespace]:
        return [SimpleNamespace(page_content=f"Transcript for: {question}")]


class QaTests(unittest.TestCase):
    def tearDown(self) -> None:
        _get_client.cache_clear()

    def test_requires_gemini_api_key(self) -> None:
        with patch.object(settings, "gemini_api_key", ""):
            with self.assertRaisesRegex(MissingGeminiApiKey, "GEMINI_API_KEY"):
                _get_client()

    def test_creates_client_with_configured_api_key(self) -> None:
        with (
            patch.object(settings, "gemini_api_key", "test-key"),
            patch("app.services.qa.genai.Client") as client_factory,
        ):
            client = _get_client()

        self.assertIs(client, client_factory.return_value)
        client_factory.assert_called_once_with(api_key="test-key")

    def test_uses_retrieved_transcript_for_answer(self) -> None:
        interaction = SimpleNamespace(output_text=" grounded answer ")
        client = SimpleNamespace(
            interactions=SimpleNamespace(create=Mock(return_value=interaction))
        )
        with patch("app.services.qa._get_client", return_value=client):
            answer = run_qa(Retriever(), "What is mentioned?")

        self.assertEqual(answer, "grounded answer")
        request = client.interactions.create.call_args.kwargs
        self.assertEqual(request["model"], settings.gemini_model)
        self.assertFalse(request["store"])
        prompt_value = request["input"]
        self.assertIn("Transcript for: What is mentioned?", prompt_value)
        self.assertIn("Question: What is mentioned?", prompt_value)

    def test_reports_api_failures_without_raw_provider_error(self) -> None:
        client = SimpleNamespace(
            interactions=SimpleNamespace(
                create=Mock(side_effect=RuntimeError("private provider details"))
            )
        )
        with patch("app.services.qa._get_client", return_value=client):
            with self.assertRaises(GeminiInferenceError) as error:
                run_qa(Retriever(), "Question?")

        self.assertNotIn("private provider details", str(error.exception))


if __name__ == "__main__":
    unittest.main()
