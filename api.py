"""
api.py — Optional FastAPI wrapper around the signal detection pipeline.

Install extras first:
    pip install fastapi uvicorn

Run:
    uvicorn api:app --reload --port 8000

Endpoints:
    POST /detect          → run detection for a list of companies
    GET  /signals         → read all saved signals from JSON
    GET  /signals/{company} → filter saved signals by company name
"""

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import JSONResponse
    from pydantic import BaseModel
except ImportError:
    raise SystemExit(
        "FastAPI not installed. Run: pip install fastapi uvicorn"
    )

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from signals.mass_hiring import detect_mass_hiring
from output.output_handler import save_signals
from config import JSON_OUTPUT_FILE

app = FastAPI(
    title="Vikaas.ai Signal Detection API",
    description="Detects mass hiring / scale-up signals from public news sources.",
    version="1.0.0",
)


class DetectRequest(BaseModel):
    companies: list[str]
    min_score: int = 15


@app.post("/detect", summary="Run signal detection for given companies")
def detect(req: DetectRequest):
    if not req.companies:
        raise HTTPException(status_code=400, detail="'companies' list must not be empty.")

    import config
    config.MIN_SCORE_TO_EMIT = req.min_score

    signals = detect_mass_hiring(req.companies)
    paths = save_signals(signals)

    results = []
    for s in signals:
        d = {
            "company": s.company,
            "signal_type": s.signal_type,
            "source_url": s.source_url,
            "matched_keywords": s.matched_keywords,
            "numeric_signals": s.numeric_signals,
            "signal_score": s.signal_score,
            "detected_at": s.detected_at,
            "reason": s.reason,
        }
        if s.published:
            d["published"] = s.published.isoformat()
        results.append(d)

    return {"total": len(results), "signals": results, "saved_to": paths}


@app.get("/signals", summary="Return all saved signals from JSON store")
def get_all_signals():
    if not os.path.exists(JSON_OUTPUT_FILE):
        return {"total": 0, "signals": []}
    with open(JSON_OUTPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {"total": len(data), "signals": data}


@app.get("/signals/{company}", summary="Filter saved signals by company name")
def get_signals_by_company(company: str):
    if not os.path.exists(JSON_OUTPUT_FILE):
        return {"total": 0, "signals": []}
    with open(JSON_OUTPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    filtered = [r for r in data if r.get("company", "").lower() == company.lower()]
    return {"total": len(filtered), "signals": filtered}
