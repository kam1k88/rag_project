import streamlit as st
import subprocess
from search import search
from generate import generate_answer

st.set_page_config(page_title="Local Secure RAG", layout="wide")
st.title("🔒 Local Secure RAG")
st.caption("BAAI/bge-m3 + BGE-Reranker-v2-m3 + Qwen2.5-7B-Instruct (он-прем)")

# -------------------
# 🧱 Панель переиндексации
# -------------------
st.sidebar.header("🧱 Индексация")
st.sidebar.write("Добавь файлы в `docs/` и нажми кнопку для обновления базы.")

if st.sidebar.button("♻️ Переиндексировать сейчас"):
    st.sidebar.info("⏳ Запускаем `ingest.py`... Это может занять 10–30 минут.")
    log_area = st.empty()
    with st.spinner("🧠 Индексируем документы..."):
        process = subprocess.Popen(
            ["python", "ingest.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
        )
        log_text = ""
        for line in process.stdout:
            log_text += line
            log_area.text(log_text[-4000:])  # показываем последние строки
        process.wait()
    st.sidebar.success("✅ Индексация завершена!")

# -------------------
# ❓ Основной интерфейс QA
# -------------------
st.subheader("❓ Вопрос к базе")
query = st.text_area(
    "Введите вопрос",
    placeholder="Когда был принят ГОСТ Р 56939-2016?",
    height=120,
)

col1, col2 = st.columns(2)
with col1:
    top_k = st.number_input("Top-K (ретривер)", min_value=1, max_value=50, value=20, step=1)
with col2:
    top_n = st.number_input("Top-N (rerank)", min_value=1, max_value=20, value=5, step=1)

# ✅ чекбокс для управления расширением запроса
expand = st.checkbox("🔁 Расширять запрос синонимами (приказ → требование и т.д.)", value=True)

if st.button("🔍 Найти и ответить") and query.strip():
    with st.spinner("🧩 Ищем контекст и генерируем ответ..."):
        try:
            hits = search(query, top_k=top_k, top_n_rerank=top_n) if expand else search(query, top_k=top_k, top_n_rerank=top_n)
        except Exception as e:
            st.error(f"Ошибка при поиске: {e}")
            hits = []

        if not hits:
            st.warning("Контекст не найден. Проверь индекс (`python ingest.py`).")
        else:
            st.subheader("📄 Контекст (после rerank)")
            for i, h in enumerate(hits, 1):
                st.markdown(f"**{i}.** *Score:* `{h.get('score', 0):.3f}`")
                st.write(h.get('content', '')[:800])
                st.divider()

        try:
            answer = generate_answer(query)
            st.subheader("🧠 Ответ")
            st.write(answer)
        except Exception as e:
            st.error(f"Ошибка генерации: {e}")

st.divider()
st.caption("Для локальной работы: Python 3.11 + CUDA 12.1 + Torch 2.6 + Ollama (Qwen 2.5 7B Instruct)")
