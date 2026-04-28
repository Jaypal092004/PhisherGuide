from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyUrl

class Settings(BaseSettings):
    app_env: str = "development"
    log_level: str = "INFO"
    
    # Database
    database_url: str
    
    # Redis
    redis_url: str
    
    # Kafka
    kafka_bootstrap_servers: str
    
    # Model Thresholds
    ensemble_threshold_high: float = 0.80
    ensemble_threshold_medium: float = 0.50
    
    # Threat Intel
    virustotal_api_key: str | None = None
    
    # MLflow
    mlflow_tracking_uri: str = "http://localhost:5000"

    # Incident Response Thresholds
    ir_threshold_critical: float = 0.95
    ir_threshold_high: float = 0.80
    
    # Model configuration
    use_mock_models: bool = True
    xgb_model_path: str = "mlflow_artifacts/xgb.pkl"
    
    # Ensemble Weights
    ensemble_weight_bert: float = 0.25
    ensemble_weight_url: float = 0.30
    ensemble_weight_xgb: float = 0.35
    ensemble_weight_gnn: float = 0.10
    
    # Feature Extraction
    suspicious_url_keywords: list[str] = ['login', 'verify', 'update', 'secure', 'account', 'bank', 'paypal', 'signin', 'auth']
    urgency_keywords: list[str] = ['urgent', 'immediate', 'action required', 'suspended', 'limited', 'unauthorized']
    threat_brands: list[str] = ['paypal', 'amazon', 'apple', 'microsoft', 'netflix', 'bank', 'chase', 'wells fargo']

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
