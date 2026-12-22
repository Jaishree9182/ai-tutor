
import re

CHUNK_SIZE = 140
CHUNK_OVERLAP = 30


def split_into_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def create_chunks(pages):

    chunks = []
    chunk_id = 0

    for page_data in pages:

        sentences = split_into_sentences(page_data["text"])

        current_words = []

        for sentence in sentences:

            words = sentence.split()

            if len(current_words) + len(words) > CHUNK_SIZE:

                if current_words:

                    chunks.append({
                        "chunk_id": chunk_id,
                        "page": page_data["page"],
                        "text": " ".join(current_words)
                    })

                    chunk_id += 1

                    current_words = current_words[-CHUNK_OVERLAP:]

            current_words.extend(words)

        if current_words:

            chunks.append({
                "chunk_id": chunk_id,
                "page": page_data["page"],
                "text": " ".join(current_words)
            })

            chunk_id += 1

    return chunks
