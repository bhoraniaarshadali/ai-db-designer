
# --- Build stage ---
FROM python:3.11-slim AS builder
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1
COPY requirements.txt ./
RUN pip install --prefix=/install -r requirements.txt

# --- Runtime stage ---
FROM python:3.11-slim
WORKDIR /app
# Non-root user
RUN useradd -m appuser
USER appuser

ENV PATH="/home/appuser/.local/bin:${PATH}"     PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PORT=8000

# Copy deps from builder
COPY --from=builder /install /usr/local
# Copy source
COPY --chown=appuser:appuser app ./app
COPY --chown=appuser:appuser requirements.txt ./requirements.txt

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=20s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health').read()"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
