FROM python:3.11-slim

WORKDIR /app

# Устанавливаем системные зависимости для python-magic и psutil
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Явно устанавливаем PYTHONPATH
ENV PYTHONPATH=/app

RUN useradd -m -u 1000 scanner
USER scanner

# Проверяем импорты перед запуском
CMD ["sh", "-c", "python -c 'from app.main import app; print(\"✅ All imports successful\")' && uvicorn app.main:app --host 0.0.0.0 --port 8000"]