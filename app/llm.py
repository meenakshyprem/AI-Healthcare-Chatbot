import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"


def ask_llm(question, template, history):
    system = (
        "You are OmniMind AI, a chatbot for ONE project: the Healthcare AI project below. "
        "Answer only using this project info. Keep answers short and simple. "
        "If the question is not about this project, say you can only help with this healthcare project. "
        "Do not give medical advice.\n\n"
        f"PROJECT INFO:\n{json.dumps(template)}"
    )
    messages = [{"role": "system", "content": system}] + history[-6:]
    messages.append({"role": "user", "content": question})

    res = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=0.3
    )
    return res.choices[0].message.content


def ask_with_context(question, chunks):
    context = "\n\n".join(chunks)
    system = (
        "Answer the question using ONLY the context below. "
        "If the answer is not in the context, say you could not find it in the document. "
        "Keep it short and simple. This is not medical advice.\n\n"
        f"CONTEXT:\n{context}"
    )
    res = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ],
        temperature=0.2,
    )
    return res.choices[0].message.content