FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt prometheus-client==0.22.1
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels && useradd -u 10001 -m appuser
COPY app.py .
COPY k8s/metrics_app.py .
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn","--workers","1","--bind","0.0.0.0:8000","metrics_app:application"]
