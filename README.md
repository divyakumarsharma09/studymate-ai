# StudyMate AI

An AI study assistant for students, built with FastAPI, Streamlit and the Gemini API.

## Features

- Chat with memory: conversations are saved in SQLite and can be reopened
- PDF question answering (RAG) with page numbers, and a refusal when the answer is not in the document
- Summaries in three lengths
- Study modes: explanation, revision notes, short and long exam questions
- Interactive multiple-choice quiz with scoring
- Code assistant: explain code, find bugs, write examples, answer programming questions
- Image assistant: describe images, explain diagrams, read text, answer questions

## Tech stack

Python 3.12, FastAPI, Streamlit, Google Gemini API, ChromaDB, PyMuPDF, SQLite, Pydantic, pytest

## How it works

```
Streamlit  ->  FastAPI  ->  Gemini API
                       ->  SQLite (conversations)
                       ->  ChromaDB (PDF chunks and embeddings)
```

For PDF questions, the text is split into overlapping chunks and embedded. The 4 most similar chunks are sent to the model, which is told to answer only from them.

## Project structure

```
studymate-ai/
├── backend/       # API, routes, services, RAG, database
├── frontend/      # Streamlit pages
├── tests/         # automatic tests
├── evaluation/    # PDF assistant evaluation
├── pytest.ini
└── requirements.txt
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Health check |
| POST | `/chat` | Chat with memory |
| GET | `/conversations` | List chats |
| GET | `/conversations/{conversation_id}` | Open one chat |
| POST | `/upload-pdf` | Upload a PDF |
| GET | `/documents` | List PDFs |
| POST | `/ask-pdf` | Ask about a PDF |
| POST | `/summarize` | Summarize text or a PDF |
| POST | `/study` | Study modes |
| POST | `/quiz` | Generate a quiz |
| POST | `/code` | Code assistant |
| POST | `/image` | Image assistant |

## How to run

1. `python -m venv venv`
2. `venv\Scripts\activate` (Windows)
3. `pip install -r requirements.txt`
4. Create a `.env` file:
   ```
   GEMINI_API_KEY=your-key-here
   GEMINI_MODEL=your-model-id-here
   GEMINI_EMBED_MODEL=gemini-embedding-001
   ```
5. Terminal 1: `uvicorn backend.main:app --reload`
6. Terminal 2: `streamlit run frontend/app.py`
7. Open `http://localhost:8501`

## Testing and evaluation

- 20 automatic tests pass (`python -m pytest -v`)
- PDF assistant evaluation on a 10-page Agile guide:

| Measure | Result |
|---|---|
| Expected page retrieved | 8/8 |
| Answers with an expected keyword | 8/8 |
| Correct refusals | 3/3 |
| Average time per question | 2.1 s |

This is a small test on one document, so it does not guarantee the same accuracy on other PDFs.

## Limitations

- No user accounts, so it is not ready for public deployment
- Scanned PDFs are not supported
- Long chat histories are not trimmed
- AI answers can be wrong and should be checked
- Text and images are sent to Google, so do not upload private data
- Free-tier API limits apply

## Roadmap

- Access code and rate limits, then deployment
- Web search and voice input
