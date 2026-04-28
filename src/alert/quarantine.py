import logging
from config.settings import settings
from src.db.models import ActionEnum, VerdictEnum

logger = logging.getLogger(__name__)

class QuarantineManager:
    def __init__(self):
        self.high_threshold = settings.ensemble_threshold_high * 100
        self.med_threshold = settings.ensemble_threshold_medium * 100

    def evaluate_action(self, threat_score: float) -> tuple[VerdictEnum, ActionEnum, str]:
        """
        Determines the verdict and action based on the threat score.
        """
        if threat_score >= self.high_threshold:
            verdict = VerdictEnum.phishing
            action = ActionEnum.quarantine
            reason = f"Threat score {threat_score:.1f}/100 exceeds auto-quarantine threshold ({self.high_threshold})"
        elif threat_score >= self.med_threshold:
            verdict = VerdictEnum.suspicious
            action = ActionEnum.flag_for_review
            reason = f"Threat score {threat_score:.1f}/100 flagged for SOC analyst review"
        else:
            verdict = VerdictEnum.clean
            action = ActionEnum.allow
            reason = "Threat score below risk threshold"
            
        # Log to simulated SIEM
        self._emit_siem_event(verdict, action, threat_score, reason)
            
        return verdict, action, reason

    def _emit_siem_event(self, verdict: VerdictEnum, action: ActionEnum, score: float, reason: str):
        # In a real system, this would push to Kafka/Splunk
        if action != ActionEnum.allow:
            logger.warning(f"[SIEM ALERT] Verdict: {verdict.value.upper()} | Action: {action.value} | Score: {score:.1f} | Reason: {reason}")
