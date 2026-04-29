from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_, func
from src.api.schemas import EmailPayload, AnalysisResponse
from src.models.registry import registry
from src.alert.quarantine import QuarantineManager
from src.recovery.incident_response import IncidentResponder
from src.db.session import get_db, engine
from src.db.models import Base, AnalysisLog, VerdictEnum, ActionEnum
from config.settings import settings
import time
import os
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Phishing Detection API",
    description="Enterprise-grade phishing detection and automated response.",
    version="0.1.0"
)

# Serve static files for the dashboard
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/dashboard", StaticFiles(directory=static_path, html=True), name="static")

quarantine_manager = QuarantineManager()
incident_responder = IncidentResponder()

@app.on_event("startup")
async def startup():
    logger.info("Starting Phishing Detection API...")
    
    # 1. Initialize Database
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables verified/created successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        # In a real production app, we might want to exit here
        # but for development we'll allow it to continue to see other errors
    
    # 2. Check Model Registry
    if registry.use_mock:
        logger.warning("Running with MOCK models. Real inference is disabled.")
    else:
        logger.info("Running with REAL models. Loading weights...")

from src.scoring.engine import scoring_engine

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_email(payload: EmailPayload, db: AsyncSession = Depends(get_db)):
    try:
        res = await scoring_engine.analyze_and_log(payload, db)
        
        return AnalysisResponse(
            message_id=payload.message_id,
            threat_score=res["threat_score"],
            verdict=res["verdict"].value,
            action=res["action"].value,
            reason=res["reason"],
            model_scores=res["model_scores"]
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.get("/api/alerts")
async def get_alerts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AnalysisLog).order_by(desc(AnalysisLog.timestamp)).limit(100)
    )
    logs = result.scalars().all()
    return logs

@app.get("/api/search")
async def search_alerts(q: str = "", verdict: str = "all", db: AsyncSession = Depends(get_db)):
    filters = []
    if q:
        filters.append(
            or_(
                AnalysisLog.subject.ilike(f"%{q}%"),
                AnalysisLog.sender.ilike(f"%{q}%"),
                AnalysisLog.body.ilike(f"%{q}%")
            )
        )
    
    if verdict and verdict != "all":
        verdicts = [v.strip() for v in verdict.split(",") if v.strip()]
        if verdicts:
            filters.append(AnalysisLog.verdict.in_(verdicts))
    
    query = select(AnalysisLog)
    if filters:
        query = query.where(*filters)
    
    query = query.order_by(desc(AnalysisLog.timestamp))
    
    result = await db.execute(query)
    return result.scalars().all()

@app.get("/api/config")
async def get_config():
    return {
        "threshold_high": settings.ensemble_threshold_high,
        "threshold_medium": settings.ensemble_threshold_medium,
        "use_mock": settings.use_mock_models,
        "ir_threshold_critical": settings.ir_threshold_critical,
        "ir_threshold_high": settings.ir_threshold_high,
        "weights": {
            "bert": settings.ensemble_weight_bert,
            "url": settings.ensemble_weight_url,
            "xgb": settings.ensemble_weight_xgb,
            "gnn": settings.ensemble_weight_gnn
        }
    }

@app.patch("/api/config")
async def update_config(data: dict):
    if "threshold_high" in data:
        settings.ensemble_threshold_high = float(data["threshold_high"])
    if "threshold_medium" in data:
        settings.ensemble_threshold_medium = float(data["threshold_medium"])
    return {"status": "updated", "threshold_high": settings.ensemble_threshold_high, "threshold_medium": settings.ensemble_threshold_medium}

@app.get("/api/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Aggregated statistics for dashboard widgets."""
    total = (await db.execute(select(func.count(AnalysisLog.id)))).scalar() or 0
    phishing = (await db.execute(select(func.count(AnalysisLog.id)).where(AnalysisLog.verdict == VerdictEnum.phishing))).scalar() or 0
    suspicious = (await db.execute(select(func.count(AnalysisLog.id)).where(AnalysisLog.verdict == VerdictEnum.suspicious))).scalar() or 0
    avg_score = (await db.execute(select(func.avg(AnalysisLog.threat_score)))).scalar() or 0.0
    return {
        "total_scanned": total,
        "phishing_blocked": phishing,
        "suspicious_flagged": suspicious,
        "mean_threat_level": round(float(avg_score), 1)
    }

@app.get("/api/network-graph")
async def get_network_graph(db: AsyncSession = Depends(get_db)):
    """Build a network graph of sender relationships from analysis logs."""
    result = await db.execute(select(AnalysisLog).order_by(desc(AnalysisLog.timestamp)).limit(100))
    logs = result.scalars().all()
    
    nodes = {}
    edges = []
    
    for log in logs:
        sender_domain = log.sender.split('@')[-1] if '@' in log.sender else log.sender
        
        # Sender node
        if log.sender not in nodes:
            nodes[log.sender] = {
                "id": log.sender,
                "label": log.sender,
                "type": "sender",
                "threat_level": log.threat_score,
                "verdict": log.verdict.value if log.verdict else "unknown",
                "count": 1
            }
        else:
            nodes[log.sender]["count"] += 1
            nodes[log.sender]["threat_level"] = max(nodes[log.sender]["threat_level"], log.threat_score)
        
        # Domain node
        if sender_domain not in nodes:
            nodes[sender_domain] = {
                "id": sender_domain,
                "label": sender_domain,
                "type": "domain",
                "threat_level": log.threat_score,
                "verdict": log.verdict.value if log.verdict else "unknown",
                "count": 1
            }
        else:
            nodes[sender_domain]["count"] += 1
        
        # URL nodes
        for url in (log.urls or []):
            url_short = url[:60]
            if url not in nodes:
                nodes[url] = {
                    "id": url,
                    "label": url_short,
                    "type": "url",
                    "threat_level": log.threat_score,
                    "verdict": log.verdict.value if log.verdict else "unknown",
                    "count": 1
                }
            edges.append({"from": log.sender, "to": url, "score": log.threat_score})
        
        edges.append({"from": log.sender, "to": sender_domain, "score": log.threat_score})
    
    return {"nodes": list(nodes.values()), "edges": edges}

@app.post("/api/quarantine/{message_id}")
async def quarantine_message(message_id: str, db: AsyncSession = Depends(get_db)):
    """Manually quarantine a specific message."""
    result = await db.execute(select(AnalysisLog).where(AnalysisLog.message_id == message_id))
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Message not found")
    
    log.action = ActionEnum.quarantine
    log.verdict = VerdictEnum.phishing
    log.reason = f"Manually quarantined by analyst. Original score: {log.threat_score:.1f}"
    await db.commit()
    return {"status": "quarantined", "message_id": message_id}

@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(static_path, "index.html"))

@app.get("/health")
async def health_check():
    return {"status": "ok", "models_loaded": not registry.use_mock, "mock_mode": registry.use_mock}
