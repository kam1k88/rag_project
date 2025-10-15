# ingest.py — RAG-индексация с BGE-M3 и прогрессом
import math, time, torch, glob
from datetime import timedelta
from langchain_community.document_loaders import (
    PyPDFLoader,
    UnstructuredWordDocumentLoader,
    UnstructuredRTFLoader,
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
torch.set_num_threads(4)

# --- эмбеддер BGE-M3 ---
from langchain_huggingface import HuggingFaceEmbeddings

embedder = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": "cuda"},
    encode_kwargs={"batch_size": 64, "normalize_embeddings": True},
)

def load_all_docs():
    loaders = []
    for p in glob.glob("docs/*.pdf"):  loaders.append(PyPDFLoader(p))
    for p in glob.glob("docs/*.docx"): loaders.append(UnstructuredWordDocumentLoader(p))
    for p in glob.glob("docs/*.rtf"):  loaders.append(UnstructuredRTFLoader(p))
    docs = []
    for l in loaders:
        try:
            docs.extend(l.load())
        except Exception as e:
            print(f"[WARN] пропущен: {getattr(l,'file_path','unknown')} -> {e}")
    return docs

def main():
    print("📥 Загружаем документы из docs/ ...")
    all_docs = load_all_docs()
    print(f"✅ Загружено документов: {len(all_docs)}")
    if not all_docs:
        print("⚠️  Положи файлы в docs/ и запусти снова.")
        return

    splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=100)
    chunks = splitter.split_documents(all_docs)
    print(f"✅ Получено чанков: {len(chunks)}")

    vs = Chroma(
        collection_name="tk362",
        embedding_function=embedder,
        persist_directory="./chroma_index"
    )

    batch_size = 1500
    total_batches = math.ceil(len(chunks) / batch_size)
    start_all = time.time()

    for i in range(total_batches):
        start = i * batch_size
        end = min(start + batch_size, len(chunks))
        part = chunks[start:end]
        print(f"\n➡️ Индексируем чанки {start+1}-{end} из {len(chunks)} "
              f"({i+1}/{total_batches}) ...", flush=True)

        t0 = time.time()
        vs.add_documents(part)
        t1 = time.time()

        batch_time = t1 - t0
        done = end
        remaining = len(chunks) - done
        eta = remaining / batch_size * batch_time
        print(f"✅ Батч {i+1}/{total_batches} готов за {batch_time:.1f} сек. "
              f"Осталось примерно {timedelta(seconds=int(eta))}.")

    total_time = time.time() - start_all
    print(f"\n🎉 Индексация завершена. Всего чанков: {len(chunks)}")
    print(f"⏱️  Общее время: {timedelta(seconds=int(total_time))}")
    print("💾 Индекс сохранён в ./chroma_index")

if __name__ == "__main__":
    main()
