
import numpy as np

from app.config import TOP_K, MIN_SIM
from app.embeddings import create_embedding
from app.store import load_chunks, load_embeddings


def cosine_similarity(vector_a, vector_b):
    vector_a = np.array(vector_a)
    vector_b = np.array(vector_b)

    denominator = (
        np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
    )

    if denominator == 0:
        return 0.0

    return float(np.dot(vector_a, vector_b) / denominator)


async def retrieve_chunks(topic_id, question):

    chunks = load_chunks(topic_id)
    embeddings = load_embeddings(topic_id)

    question_embedding = await create_embedding(question)

    scores = []

    for index, stored_embedding in enumerate(embeddings):

        score = cosine_similarity(
            question_embedding,
            stored_embedding
        )

        scores.append((index, score))

    scores.sort(key=lambda item: item[1], reverse=True)

    best_matches = scores[:TOP_K]
    
    print("Best similarity:", best_matches[0][1])

    print("\nQuestion:", question)
    print("Top matches:", best_matches)
    
    for index, score in best_matches:
        print(
            "Page:", chunks[index]["page"],
            "| Similarity:", round(score, 3)
    )




    if not best_matches or best_matches[0][1] < MIN_SIM:
        return []



    results = []

    for index, score in best_matches:
        chunk = chunks[index].copy()
        chunk["similarity"] = score
        results.append(chunk)

    return results
