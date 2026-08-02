"""
Thin wrapper around LangChain + Google Gemini so every other service
(summarization, RAG chat, follow-up email) shares one configured chat model
instance instead of re-instantiating the client everywhere.
"""
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings


def get_llm(temperature: float = 0.3) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=temperature,
        convert_system_message_to_human=True,
    )
