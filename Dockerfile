# Image de production pour l'API BRVM Advisor (FastAPI + ML + auth)
FROM python:3.11-slim

WORKDIR /code

# Dépendances système nécessaires à psycopg2 et à la compilation de certains paquets ML
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code de l'application
COPY app/ ./app/
COPY models/ ./models/
COPY data/ ./data/
COPY *.py ./
COPY deploiement/ ./deploiement/

# Utilisateur non-root (bonne pratique sécurité)
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# gunicorn pilote plusieurs workers uvicorn (meilleur pour la prod qu'un uvicorn seul)
CMD ["gunicorn", "app.main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000", \
     "--timeout", "60"]
