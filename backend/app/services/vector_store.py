from functools import lru_cache

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings

splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=100)


@lru_cache(maxsize=1)
def _get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=settings.embedding_model)


def build_retriever(transcript: str) -> BaseRetriever:
    documents: list[Document] = splitter.create_documents([transcript])
    vector_store = FAISS.from_documents(documents, _get_embeddings())
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4},
    )
