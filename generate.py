
from search import search
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:7b-instruct"

SYSTEM_PROMPT = (
    "Ты — эксперт по ГОСТ и стандартам безопасности.\n"
    "Отвечай по фактам, строго на русском, ссылаясь на контекст.\n"
    "Если не уверен — скажи, что не найдено. Не выдумывай.\n"
)

def build_prompt(query, context_blocks):
    if context_blocks:
        context = "\n\n".join([block.get("content","") for block in context_blocks])
        return f"{SYSTEM_PROMPT}\n\nКонтекст:\n{context}\n\nВопрос: {query}\nОтвет:"
    else:
        return f"{SYSTEM_PROMPT}\n\nКонтекст отсутствует (документы не найдены).\nВопрос: {query}\nОтвет:"

def generate_answer(query):
    top_docs = search(query)
    prompt = build_prompt(query, top_docs)

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        if response.ok:
            return response.json().get("response", "").strip()
        else:
            return f"Ошибка генерации: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Ошибка запроса к Ollama: {e}"
