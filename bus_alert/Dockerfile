FROM python:3.12-slim

# Install only what we need — no browser required for this service
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as non-root for better security
RUN useradd -m appuser
USER appuser

CMD ["python", "main.py"]
