from functools import lru_cache

from langchain_huggingface import HuggingFaceEndpoint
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


class MissingHuggingFaceConfiguration(RuntimeError):
    pass


class HuggingFaceInferenceError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _get_model() -> HuggingFaceEndpoint:
    if not settings.huggingfacehub_api_token:
        raise MissingHuggingFaceConfiguration(
            "Set HUGGINGFACEHUB_API_TOKEN in backend/.env."
        )
    if not settings.huggingface_endpoint_url:
        raise MissingHuggingFaceConfiguration(
            "Set HUGGINGFACE_ENDPOINT_URL in backend/.env to your running "
            "Hugging Face Inference Endpoint URL."
        )

    return HuggingFaceEndpoint(
        endpoint_url=settings.huggingface_endpoint_url,
        task="text-generation",
        huggingfacehub_api_token=settings.huggingfacehub_api_token,
        max_new_tokens=512,
        temperature=0.1,
    )


def run_qa(retriever: BaseRetriever, question: str) -> str:
    documents = retriever.invoke(question)
    context = "\n\n".join(document.page_content for document in documents)
    try:
        answer = _get_model().invoke(
            prompt.format(context=context, question=question)
        )
    except MissingHuggingFaceConfiguration:
        raise
    except Exception as error:
        raise HuggingFaceInferenceError(
            "The Hugging Face Inference Endpoint request failed. Check that the "
            "endpoint is running, serves a text-generation model, and the token "
            "has permission to use it."
        ) from error

    return answer.strip()
