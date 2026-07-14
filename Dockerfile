FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        poppler-utils \
        curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY digitize_book.py download_models.sh ./
RUN chmod +x download_models.sh && ./download_models.sh

# Mount your scans into /data and write output back out to /data
VOLUME ["/data"]

ENTRYPOINT ["python3", "digitize_book.py"]
