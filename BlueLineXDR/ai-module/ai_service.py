import json
from pathlib import Path
from typing import Any, Dict, Optional
from fastapi import FastAPI, HTTPException, Query
from classification.alert_classifier import AlertClassifierAI

app = FastAPI(title="BlueLineXDR AI Engine", version="1.0.0")
_classifier = AlertClassifierAI()
DATA_FILE = Path(__file__).resolve().parent / "data" / "synthetic_alerts_1200.json"

def _load_alerts() -> list[dict[str, Any]]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "dataset_ready": DATA_FILE.exists(), "total_alerts": len(_load_alerts()) if DATA_FILE.exists() else 0}

@app.post("/classify")
def classify(features: Dict[str, Any]) -> Dict[str, Any]:
    return _classifier.predict(features)

@app.get("/alerts")
def list_alerts(limit: int = Query(50, ge=1, le=1200), offset: int = Query(0, ge=0), category: Optional[str] = None) -> Dict[str, Any]:
    try:
        items = _load_alerts()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    if category:
        items = [x for x in items if str(x.get("category", "")).lower() == category.lower()]
    return {"total": len(items), "offset": offset, "limit": limit, "items": items[offset:offset + limit]}
