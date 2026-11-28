# OmniMind AI - Healthcare

A chatbot that explains a Healthcare AI project and answers questions from uploaded medical documents. Built with FastAPI, Groq LLM and RAG.

## Features
- Healthcare-only project chatbot with follow-up questions
- Upload a PDF or TXT and ask questions about it (RAG)
- REST API with Swagger docs, API key, rate limiting
- Simple web chat interface

## Setup
1. `python -m venv venv` then activate it
2. `pip install -r requirements.txt`
3. Create `.env`:
   ```
   GROQ_API_KEY=your_groq_key
   APP_API_KEY=your_own_secret
   ```
4. `uvicorn app.main:app --reload`
5. Open http://127.0.0.1:8000 (chat) or http://127.0.0.1:8000/docs (API docs)

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/chat/start | Start a chat |
| POST | /api/chat/message | Send a message |
| GET | /api/project | Full healthcare project |
| POST | /api/documents/upload | Upload PDF/TXT (needs x-api-key) |
| POST | /api/documents/chat | Ask about the document (needs x-api-key) |

## Tests
`python -m pytest -v`

## Docker
```
docker build -t omnimind .
docker run -p 8000:8000 --env-file .env omnimind
```

## Note
Research and decision-support prototype only. Not medical advice.