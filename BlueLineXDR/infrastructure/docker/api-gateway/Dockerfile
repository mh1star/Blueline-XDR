FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY platform-core /app/platform-core
COPY automation-module/routing-engine /app/automation-module/routing-engine
COPY automation-module/approval-system /app/automation-module/approval-system
COPY automation-module/incident-workflow /app/automation-module/incident-workflow
COPY forensics-module/forensics-hub /app/forensics-module/forensics-hub
COPY forensics-module/evidence-collector /app/forensics-module/evidence-collector
ENV PYTHONPATH=/app/platform-core:/app/automation-module/routing-engine:/app/automation-module/approval-system:/app/automation-module/incident-workflow:/app/forensics-module/forensics-hub:/app/forensics-module/evidence-collector
USER 10001
EXPOSE 8000
WORKDIR /app/platform-core/api-gateway
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
