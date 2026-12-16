FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m rag && mkdir data && chown rag data
COPY src src
COPY config config
COPY examples examples
USER rag
ENTRYPOINT ["python", "-m", "src"]
