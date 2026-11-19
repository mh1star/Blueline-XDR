"""AI engine HTTP service (port 8005). Called by the API gateway; never talks to the DB directly."""
from typing import Any, Dict
from fastapi import FastAPI
from classification.alert_classifier import AlertClassifierAI

app = FastAPI(title="BlueLineXDR AI Engine", version="1.0.0")
_classifier = AlertClassifierAI()


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/classify")
def classify(features: Dict[str, Any]) -> Dict[str, Any]:
    return _classifier.predict(features)
