from functools import lru_cache

from google import genai
from langchain_core.prompts import PromptTemplate
from langchain_core.retrievers import BaseRetriever

from app.core.config import settings

prompt = PromptTemplate(
    template="""You are a helpful assistant.
Answer only from the provided YouTube transcript context.
If the context does not contain the answer, say you don't know.

Transcript context:
{context}

Question: {question}
""",
    input_variables=["context", "question"],
)


class MissingGeminiApiKey(RuntimeError):
    pass


class GeminiInferenceError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _get_client() -> genai.Client:
    if not settings.gemini_api_key:
        raise MissingGeminiApiKey("Set GEMINI_API_KEY in backend/.env.")
    return genai.Client(api_key=settings.gemini_api_key)


def run_qa(retriever: BaseRetriever, question: str) -> str:
    documents = retriever.invoke(question)
    context = "\n\n".join(document.page_content for document in documents)
    try:
        interaction = _get_client().interactions.create(
            model=settings.gemini_model,
            input=prompt.format(context=context, question=question),
            store=False,
            generation_config={
                "temperature": 0.1,
                "max_output_tokens": 512,
            },
        )
    except MissingGeminiApiKey:
        raise
    except Exception as error:
        raise GeminiInferenceError(
            "The Gemini API request failed. Check that the API key is valid, "
            "the model is available to your account, and your quota has not "
            "been exceeded."
        ) from error

    answer = interaction.output_text
    if not answer or not answer.strip():
        raise GeminiInferenceError("Gemini returned an empty answer. Please try again.")
    return answer.strip()
