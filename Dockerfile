FROM python:3.12-slim

WORKDIR /app

# Dépendances système minimales
RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Installer le package + Flask
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt flask gunicorn

# Copier le code source
COPY render_md/ ./render_md/
COPY setup.py .
RUN pip install --no-cache-dir -e .

# Vitrine
COPY vitrine/ ./vitrine/

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "60", "vitrine.app:app"]
