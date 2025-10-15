import streamlit as st
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFaceRerank
from langchain_core.documents import Document
from langchain.schema import AIMessage, HumanMessage
from langchain_community.llms import Ollama
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

# --- Настройка эмбеддингов
embedder = HuggingFaceEmbeddings(
    model_name="sberbank-ai/ruBert-base"
)

# --- Инициализация Chroma
db = Chroma(
    persist_directory="./chroma_index",
    embedding_function=embedder
)

# --- Инициализация reranker
reranker = HuggingFaceRerank(model_name="BAAI/bge-reranker-v2-m3")

# --- LLM (локально через Ollama или LM Studio)
llm = Ollama(model="qwen2.5:7b-instruct", temperature=0.2)

# --- Промпт
prompt = PromptTemplate.from_template(
    "Вопрос пользователя:\n{question}\n\n"
    "Контекст:\n{context}\n\n"
    "Ответь кратко и по существу, используя только факты из контекста."
)

chain = LLMChain(prompt=prompt, llm=llm)

def search(query: str):
    # 1. Получаем документы по векторному поиску
    docs = db.similarity_search(query, k=10)

    if not docs:
        return "Контекст не найден. Проверь индекс (python ingest.py)."

    # 2. Перерасчёт релевантности reranker'ом
    reranked = reranker.compress_documents(query=query, documents=docs)

    # 3. Берём топ-3 документа
    top_docs = reranked[:3]
    context = "\n\n".join([d.page_content for d in top_docs])

    # 4. Генерация ответа
    try:
        response = chain.run({"question": query, "context": context})
    except Exception as e:
        return f"Ошибка генерации: {e}"

    return response
