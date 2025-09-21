# Python slim para imagem leve
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install system deps (opcional; wheels de Pillow geralmente bastam)
RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Porta do Uvicorn
EXPOSE 8000

# Use variáveis de ambiente em runtime (via docker run -e ...)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
