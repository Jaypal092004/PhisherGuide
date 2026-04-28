import logging

logger = logging.getLogger(__name__)

class IncidentResponder:
    def execute_recovery(self, user_email: str, threat_score: float):
        """
        Executes recovery actions if a user has received and potentially interacted with a highly malicious email.
        """
        from config.settings import settings
        critical_threshold = settings.ir_threshold_critical * 100
        high_threshold = settings.ir_threshold_high * 100

        if threat_score > critical_threshold:
            logger.critical(f"[INCIDENT RESPONSE] Initiating session kill and forced password reset for {user_email}")
            self._kill_active_sessions(user_email)
            self._force_password_reset(user_email)
        elif threat_score > high_threshold:
            logger.warning(f"[INCIDENT RESPONSE] Enrolling {user_email} in mandatory anti-phishing training")
            self._enroll_in_training(user_email)

    def _kill_active_sessions(self, email: str):
        # Integration with Okta/Azure AD would go here
        logger.info(f"Terminated all active SSO sessions for {email}")

    def _force_password_reset(self, email: str):
        # Integration with IAM
        logger.info(f"Triggered password reset flow for {email}")
        
    def _enroll_in_training(self, email: str):
        # Integration with LMS / Security training platform
        logger.info(f"Enrolled {email} in training module ID-404")
