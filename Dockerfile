# API do modelo de risco de atraso.
# Antes do build, gere o modelo: rode notebooks/03_modelagem_avaliacao.ipynb (cria models/modelo_risco_atraso.joblib).
#   docker build -t risco-atraso .              -> imagem da API
#   docker build --target teste -t risco-teste . -> roda os testes no build
#   docker run --rm -p 127.0.0.1:8000:8000 risco-atraso -> http://localhost:8000/docs (só na máquina local: a API não tem autenticação)
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY src/ src/

FROM base AS teste
RUN pip install --no-cache-dir pytest==9.2.0 httpx==0.28.1
COPY tests/ tests/
RUN python -m pytest -q tests

FROM base AS api
COPY models/modelo_risco_atraso.joblib models/modelo_risco_atraso.joblib
ENV MODELO=/app/models/modelo_risco_atraso.joblib
RUN useradd --create-home --uid 10001 app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/saude')"
CMD ["uvicorn", "api:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
