
import json
import os
import numpy as np

from app.config import DATA_DIR, IMG_MIN_SIM
from app.embeddings import create_embedding
from app.rag import cosine_similarity


def load_image_metadata():
    path = os.path.join(DATA_DIR, "images.json")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


async def build_image_index():
    images = load_image_metadata()

    embeddings = []

    for image in images:
        searchable_text = (
            image["title"] + " " +
            " ".join(image["keywords"]) + " " +
            image["description"]
        )

        embedding = await create_embedding(searchable_text)
        embeddings.append(embedding)

    path = os.path.join(DATA_DIR, "image_embeddings.npy")
    np.save(path, np.array(embeddings, dtype=np.float32))


async def retrieve_image(question):

    images = load_image_metadata()

    path = os.path.join(DATA_DIR, "image_embeddings.npy")
    embeddings = np.load(path)

    question_embedding = await create_embedding(question)

    best_image = None
    best_score = -1

    for index, stored_embedding in enumerate(embeddings):
        score = cosine_similarity(
            question_embedding,
            stored_embedding
        )

        if score > best_score:
            best_score = score
            best_image = images[index]

    if best_score < IMG_MIN_SIM:
        return None

    return {
        **best_image,
        "similarity": best_score
    }
