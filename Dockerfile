FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    VTF_SHOWCASE_DIR=/app/samples/demo_suite \
    VTF_DATASET_DIR=/tmp/vtf_live_suite

WORKDIR /app

COPY requirements.txt pyproject.toml README.md ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY tests ./tests
COPY samples ./samples
COPY docs ./docs

RUN pip install --no-cache-dir -e . --no-deps && chmod -R a+rX /app

EXPOSE 7860

CMD ["sh", "-c", "uvicorn vtf.server:app --host 0.0.0.0 --port ${PORT:-7860}"]
