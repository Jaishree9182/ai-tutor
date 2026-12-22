
import json
import os
import numpy as np

from app.config import DATA_DIR


def save_chunks(topic_id, chunks):
    topic_dir = os.path.join(DATA_DIR, topic_id)
    os.makedirs(topic_dir, exist_ok=True)

    file_path = os.path.join(topic_dir, "chunks.json")

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)


def save_embeddings(topic_id, embeddings):
    topic_dir = os.path.join(DATA_DIR, topic_id)
    os.makedirs(topic_dir, exist_ok=True)

    file_path = os.path.join(topic_dir, "embeddings.npy")

    np.save(file_path, np.array(embeddings, dtype=np.float32))


def load_chunks(topic_id):
    file_path = os.path.join(DATA_DIR, topic_id, "chunks.json")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_embeddings(topic_id):
    file_path = os.path.join(DATA_DIR, topic_id, "embeddings.npy")

    return np.load(file_path)
