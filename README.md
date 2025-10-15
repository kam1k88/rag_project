# rag_project — локальное окружение для PyTorch

## Быстрая инструкция (Windows PowerShell)

1. Создать venv (если ещё нет)
```powershell
python -m venv venv
```

2. Активировать
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
. .\venv\Scripts\Activate.ps1
```

3. Обновить pip и установить зависимости
```powershell
python -m pip install --upgrade pip
# если уже создали requirements.txt:
python -m pip install -r requirements.txt
# если нужно установить PyTorch с CUDA (пример для cu124):
python -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cu124 `
  torch==2.6.0+cu124 torchvision==0.21.0+cu124 torchaudio==2.6.0+cu124 -f https://download.pytorch.org/whl/torch_stable.html
# установить safetensors (по желанию)
python -m pip install safetensors==0.6.2
```

4. Тест
```powershell
python test_torch_gpu.py
```

5. Совет по переносимости
- Для других машин укажи в README, что PyTorch с +cu124 — платформо-зависимый; альтернативы: CPU-колёса или conda (pytorch-cuda).
- Не коммить venv (см. .gitignore).




binds

cd C:\Users\Арка\rag_project
.\venv\Scripts\Activate.ps1
.\venv\Scripts\python.exe -m streamlit run streamlit_app.py
python ingest.py


