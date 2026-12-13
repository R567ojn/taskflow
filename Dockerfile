FROM python:3.12-slim AS build
ENV PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --target /deps

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/deps PATH=/deps/bin:$PATH
RUN useradd -u 10001 -r -s /usr/sbin/nologin appuser \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=build /deps /deps
COPY src/ ./src/
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/healthz').status==200 else 1)"
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
