
import httpx

from app.config import OLLAMA_URL, EMBED_MODEL


async def create_embedding(text):

    url = f"{OLLAMA_URL}/api/embed"

    payload = {
        "model": EMBED_MODEL,
        "input": text
    }

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(url, json=payload)

    response.raise_for_status()

    result = response.json()

    return result["embeddings"][0]
