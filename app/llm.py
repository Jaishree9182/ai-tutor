
import httpx

from app.config import OLLAMA_URL, CHAT_MODEL


async def generate_answer(system_prompt, user_prompt):
    url = f"{OLLAMA_URL}/api/chat"

    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(url, json=payload)

    response.raise_for_status()

    result = response.json()

    return result["message"]["content"]
