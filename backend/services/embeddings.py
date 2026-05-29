import os
import google.generativeai as genai

API_KEY = os.getenv("GOOGLE_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)

EMBEDDING_MODEL = "models/gemini-embedding-001"
# DB column is vector(3072) — use full dimensionality to match
EMBEDDING_DIMS = 3072


def get_embedding(text: str) -> list[float]:
    """
    Generates a 3072-dimensional embedding for a given text chunk.
    Uses gemini-embedding-001.
    """
    if not API_KEY:
        raise ValueError("GOOGLE_API_KEY is not configured")

    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=text,
        task_type="retrieval_document",
    )
    return result["embedding"]


def get_query_embedding(text: str) -> list[float]:
    """
    Generates a 3072-dimensional embedding for a user query.
    """
    if not API_KEY:
        raise ValueError("GOOGLE_API_KEY is not configured")

    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=text,
        task_type="retrieval_query",
    )
    return result["embedding"]


def generate_answer(prompt: str) -> str:
    """
    Generates an answer using Gemini 1.5 Flash based on the provided prompt.
    """
    if not API_KEY:
        raise ValueError("GOOGLE_API_KEY is not configured")

    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(prompt)
    return response.text
