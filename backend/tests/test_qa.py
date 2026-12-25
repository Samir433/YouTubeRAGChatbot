import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.core.config import settings
from app.services.qa import (
    HuggingFaceInferenceError,
    MissingHuggingFaceConfiguration,
    _get_model,
    run_qa,
)


class Retriever:
    def invoke(self, question: str) -> list[SimpleNamespace]:
        return [SimpleNamespace(page_content=f"Transcript for: {question}")]


class QaTests(unittest.TestCase):
    def tearDown(self) -> None:
        _get_model.cache_clear()

    def test_requires_configured_inference_endpoint(self) -> None:
        with (
            patch.object(settings, "huggingfacehub_api_token", "test-token"),
            patch.object(settings, "huggingface_endpoint_url", ""),
        ):
            with self.assertRaisesRegex(
                MissingHuggingFaceConfiguration,
                "HUGGINGFACE_ENDPOINT_URL",
            ):
                _get_model()

    def test_creates_text_generation_client_for_configured_endpoint(self) -> None:
        with (
            patch.object(settings, "huggingfacehub_api_token", "test-token"),
            patch.object(
                settings,
                "huggingface_endpoint_url",
                "https://endpoint.example",
            ),
            patch("app.services.qa.HuggingFaceEndpoint") as endpoint_factory,
        ):
            model = _get_model()

        self.assertIs(model, endpoint_factory.return_value)
        endpoint_factory.assert_called_once_with(
            endpoint_url="https://endpoint.example",
            task="text-generation",
            huggingfacehub_api_token="test-token",
            max_new_tokens=512,
            temperature=0.1,
        )

    def test_uses_retrieved_transcript_for_answer(self) -> None:
        model = SimpleNamespace(invoke=Mock(return_value=" grounded answer "))
        with patch("app.services.qa._get_model", return_value=model):
            answer = run_qa(Retriever(), "What is mentioned?")

        self.assertEqual(answer, "grounded answer")
        prompt_value = model.invoke.call_args.args[0]
        self.assertIn("Transcript for: What is mentioned?", prompt_value)
        self.assertIn("Question: What is mentioned?", prompt_value)

    def test_reports_inference_failures_without_raw_provider_error(self) -> None:
        model = SimpleNamespace(
            invoke=Mock(side_effect=RuntimeError("private provider details"))
        )
        with patch("app.services.qa._get_model", return_value=model):
            with self.assertRaises(HuggingFaceInferenceError) as error:
                run_qa(Retriever(), "Question?")

        self.assertNotIn("private provider details", str(error.exception))


if __name__ == "__main__":
    unittest.main()
