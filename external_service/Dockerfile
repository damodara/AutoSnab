FROM python:3.10-slim

WORKDIR /app

COPY external_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY external_service/ .

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/docs || exit 1

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
