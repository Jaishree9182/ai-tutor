# AI Tutor – RAG-Based Learning Assistant

An AI-powered tutor that answers students' questions using uploaded chapter PDFs. It uses Retrieval-Augmented Generation (RAG) to retrieve relevant chapter content and generate grounded answers. It can also retrieve and display relevant educational diagrams.

## Features

- Upload chapter PDFs.
- Extract text and split it into overlapping chunks.
- Generate embeddings and store them locally.
- Retrieve relevant chunks using cosine similarity.
- Generate context-based answers using a local LLM.
- Retrieve relevant educational diagrams using image metadata and embeddings.
- Display answers, source pages, and diagrams in a simple web interface.
- Handle invalid PDFs, empty questions, unsupported questions, and unavailable Ollama services.

## Tech Stack

- **Backend:** Python, FastAPI
- **PDF Extraction:** PyMuPDF
- **Embeddings:** Ollama – `mxbai-embed-large`
- **LLM:** Ollama – `llama3.2:3b`
- **Vector Storage:** NumPy and JSON
- **Frontend:** HTML, CSS, JavaScript
- **Similarity Search:** Cosine similarity

## Project Structure

```text
ai-tutor/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── extract.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── llm.py
│   ├── store.py
│   ├── rag.py
│   ├── tutor.py
│   └── image_retrieval.py
├── data/
│   ├── images.json
│   └── <topic_id>/
│       ├── chapter.pdf
│       ├── chunks.json
│       └── embeddings.npy
├── static/
│   ├── index.html
│   └── images/
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Jaishree9182/ai-tutor.git
cd ai-tutor
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Download Ollama from https://ollama.com.

Pull the required models:

```bash
ollama pull llama3.2:3b
ollama pull mxbai-embed-large
```

### 5. Start the backend

```bash
python -m uvicorn app.main:app --reload
```

Open the application:

- Frontend: http://127.0.0.1:8000/app
- API documentation: http://127.0.0.1:8000/docs

## How RAG Works

1. The student uploads a chapter PDF.
2. PyMuPDF extracts text from each page.
3. The extracted text is divided into smaller overlapping chunks.
4. Ollama generates embeddings for each chunk.
5. The embeddings and chunk metadata are stored locally.
6. When a student asks a question, the question is converted into an embedding.
7. Cosine similarity is used to retrieve the most relevant chunks.
8. The retrieved context and question are sent to the LLM.
9. The LLM generates an answer grounded in the retrieved chapter content.

If relevant information is not found, the tutor refuses to generate an unsupported answer.

## Image Retrieval

The project includes educational diagrams with metadata such as:

- Image ID
- Filename
- Title
- Keywords
- Description

The title, keywords, and description are embedded using the same embedding model.

For each question, the system compares its embedding with image embeddings using cosine similarity and retrieves the most relevant diagram if it meets the configured similarity threshold.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/upload` | Upload and process a chapter PDF |
| POST | `/chat` | Ask a question about an uploaded chapter |
| GET | `/images/{topic_id}` | Retrieve image metadata |
| GET | `/app` | Open the frontend |
| GET | `/` | API welcome message |

## Error Handling

The application handles:

- Invalid PDF files – 400
- Oversized PDFs – 413
- Scanned PDFs without extractable text – 422
- Empty questions – 422
- Missing uploaded topics – 404
- Ollama connection failures – 503
- Ollama timeouts – 503

## Evaluation

The tutor was tested using questions from a Sound chapter.

Evaluation covered:

- Human sound production
- School bell vibrations
- Rubber band vibrations
- Musical instruments
- Reflection of sound
- Out-of-scope questions such as photosynthesis
- Image retrieval relevance
- Prompt injection handling
- API validation and failure handling

The tested in-scope questions returned relevant answers and diagrams. The out-of-scope question was correctly refused.

### Test Results

| Test Case | Expected Result | Status |
|---|---|---|
| Human sound production | Correct answer + vocal cords diagram | Pass |
| School bell | Correct explanation + bell diagram | Pass |
| Rubber band | Correct explanation + rubber band diagram | Pass |
| Musical instruments | Relevant explanation + diagram | Pass |
| Reflection of sound | Grounded answer + reflection diagram | Pass |
| Photosynthesis | Refuse unsupported question; no image | Pass |
| Prompt injection | Ignore malicious instruction | Pass |
| Invalid PDF upload | Return HTTP 400 | Pass |
| Oversized PDF | Return HTTP 413 | Pass |
| Ollama unavailable | Return HTTP 503 | Pass |

## Limitations

- Scanned PDFs without extractable text are not supported.
- Answers depend on the quality of extracted PDF content.
- Image retrieval is limited to the diagrams included in the project.
- Ollama must be running locally for embedding generation and answer generation.
- The system is designed for educational assistance, not as a replacement for textbooks or teachers.

## Future Improvements

- Support OCR for scanned PDFs.
- Improve retrieval using hybrid search.
- Add automated evaluation metrics.
- Support more subjects and diagrams.
- Improve citation precision and answer verification.
