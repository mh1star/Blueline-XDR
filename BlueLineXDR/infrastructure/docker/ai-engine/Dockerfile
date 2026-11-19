FROM python:3.12-slim
WORKDIR /app
COPY ai-module/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY ai-module /app/ai-module
WORKDIR /app/ai-module
ENV PYTHONPATH=/app/ai-module
USER 10001
EXPOSE 8005
CMD ["uvicorn", "ai_service:app", "--host", "0.0.0.0", "--port", "8005"]
