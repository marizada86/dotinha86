FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /tmp/build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
WORKDIR /app/api
