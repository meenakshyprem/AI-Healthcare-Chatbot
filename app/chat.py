from app.llm import ask_llm
API_ENDPOINTS = [
    "POST /api/chat/start - start a chat",
    "POST /api/chat/message - send a message",
    "GET /api/project - get the full project",
    "POST /api/documents/upload - upload a medical document",
    "POST /api/documents/chat - ask questions about the document",
]

RAG_STEPS = [
    "Upload a medical document",
    "Split it into small chunks",
    "Convert chunks to embeddings (Sentence Transformers)",
    "Store embeddings in FAISS or ChromaDB",
    "User asks a question",
    "Find the most similar chunks",
    "Send question + chunks to the LLM",
    "Return the answer with its source",
]


def numbered(items):
    return "\n".join(f"{i}. {x}" for i, x in enumerate(items, 1))


def get_reply(text, t,history):
    q = text.lower()

    if "rag" in q:
        return "RAG workflow:\n" + numbered(RAG_STEPS)

    if "api" in q or "endpoint" in q:
        return "API endpoints:\n" + numbered(API_ENDPOINTS)

    if "plan" in q or "week" in q or "timeline" in q:
        return "12-week plan:\n" + numbered(t["timeline_12_weeks"])

    if "dataset" in q or "data" in q:
        return "Datasets:\n" + numbered(
            [f"{d['name']} ({d['use']}): {d['link']}" for d in t["datasets"]]
        )

    if "algorithm" in q or "module" in q or "model" in q:
        return "Modules and algorithms:\n" + numbered(
            [f"{m['name']}: {', '.join(m['algorithms'])}" for m in t["modules"]]
        )

    if "metric" in q or "evaluat" in q:
        return "Evaluation metrics:\n" + numbered(
            [f"{k}: {', '.join(v)}" for k, v in t["metrics"].items()]
        )

    if "stack" in q or "tool" in q or "tech" in q:
        return "Tech stack:\n" + numbered(
            [f"{k}: {v if isinstance(v, str) else ', '.join(v)}" for k, v in t["tech_stack"].items()]
        )

    if "problem" in q:
        return t["problem"]

    if "objective" in q or "goal" in q:
        return "Objectives:\n" + numbered(t["objectives"])

    if "deliverable" in q:
        return "Final deliverables:\n" + numbered(t["deliverables"])

    if "overview" in q or "project" in q:
        return f"{t['title']}\n\n{t['overview']}"

    try:
        return ask_llm(text, t, history)
    except Exception as e:
        print("LLM ERROR:", e)
        return "Sorry, the AI service is not available right now. Try one of the suggestions below."