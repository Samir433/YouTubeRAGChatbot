from functools import lru_cache

from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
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


class MissingHuggingFaceToken(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _get_model() -> ChatHuggingFace:
    if not settings.huggingfacehub_api_token:
        raise MissingHuggingFaceToken

    endpoint = HuggingFaceEndpoint(
        repo_id=settings.llm_repo,
        task="text-generation",
        huggingfacehub_api_token=settings.huggingfacehub_api_token,
        max_new_tokens=512,
        temperature=0.1,
    )
    return ChatHuggingFace(llm=endpoint)


def run_qa(retriever: BaseRetriever, question: str) -> str:
    documents = retriever.invoke(question)
    context = "\n\n".join(document.page_content for document in documents)
    response = _get_model().invoke(
        prompt.invoke({"context": context, "question": question})
    )
    content = response.content
    if isinstance(content, str):
        return content.strip()
    return "\n".join(
        block["text"]
        for block in content
        if isinstance(block, dict) and isinstance(block.get("text"), str)
    ).strip()
