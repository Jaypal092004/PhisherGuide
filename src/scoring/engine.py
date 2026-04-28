import logging
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.registry import registry
from src.alert.quarantine import QuarantineManager
from src.recovery.incident_response import IncidentResponder
from src.db.models import AnalysisLog
from src.api.schemas import EmailPayload

from src.features.threat_intel import VirusTotalClient

logger = logging.getLogger(__name__)

class ScoringEngine:
    def __init__(self):
        self.quarantine_manager = QuarantineManager()
        self.incident_responder = IncidentResponder()
        self.vt_client = VirusTotalClient()

    async def analyze_and_log(self, payload: EmailPayload, db: AsyncSession):
        # 1. Run model inference
        results = registry.analyze(payload)
        threat_score = results["threat_score"]
        model_scores = results["model_scores"]
        
        # 2. Enrich with Threat Intel (VirusTotal)
        vt_scores = []
        for url in payload.urls:
            report = await self.vt_client.get_url_report(url)
            vt_scores.append(report["malicious_score"])
        
        avg_vt_score = sum(vt_scores) / len(vt_scores) if vt_scores else 0.0
        model_scores["threat_intel"] = avg_vt_score
        logger.info(f"Analysis for {payload.message_id}: Base score {threat_score:.2f}, VT score {avg_vt_score:.2f}")
        
        # Adjust final threat score if VT is highly confident (simple boost)
        if avg_vt_score > 0.5:
            # Boost threat score if intel confirms maliciousness, capped at 100
            threat_score = min(100.0, threat_score + (avg_vt_score * 20))
            results["threat_score"] = threat_score
        
        # 2. Evaluate actions
        verdict, action, reason = self.quarantine_manager.evaluate_action(threat_score)
        
        # 3. Trigger recovery if necessary
        self.incident_responder.execute_recovery(payload.recipient, threat_score)
        
        # 4. Log to DB
        log = AnalysisLog(
            message_id=payload.message_id,
            threat_score=threat_score,
            verdict=verdict,
            action=action,
            reason=reason,
            model_scores=model_scores,
            sender=payload.sender,
            subject=payload.subject,
            body=payload.body,
            urls=payload.urls
        )
        db.add(log)
        await db.commit()
        
        return {
            "threat_score": threat_score,
            "verdict": verdict,
            "action": action,
            "reason": reason,
            "model_scores": model_scores
        }

scoring_engine = ScoringEngine()
