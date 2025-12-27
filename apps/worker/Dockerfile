FROM python:3.11-slim

WORKDIR /worker

RUN apt-get update && apt-get install -y build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /worker/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY worker /worker/worker

# Mount /api_shared from compose for shared code (optional)
ENV PYTHONPATH=/api_shared:/worker

CMD ["celery", "-A", "worker.celery_app", "worker", "--loglevel=INFO"]
