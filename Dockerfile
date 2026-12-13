FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BOOK_LOAN_DATA_DIR=/app/data

WORKDIR /app

COPY src/ ./src/
COPY tests/ ./tests/

RUN mkdir -p /app/data /app/reports

CMD ["python", "-m", "src.main"]
