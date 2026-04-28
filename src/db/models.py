from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Float, DateTime, JSON, Enum
from datetime import datetime
import enum

Base = declarative_base()

class VerdictEnum(str, enum.Enum):
    clean = "clean"
    suspicious = "suspicious"
    phishing = "phishing"

class ActionEnum(str, enum.Enum):
    allow = "allow"
    flag_for_review = "flag_for_review"
    quarantine = "quarantine"

class AnalysisLog(Base):
    __tablename__ = "analysis_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message_id: Mapped[str] = mapped_column(String, index=True, unique=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Scores
    threat_score: Mapped[float] = mapped_column(Float)
    verdict: Mapped[VerdictEnum] = mapped_column(Enum(VerdictEnum))
    action: Mapped[ActionEnum] = mapped_column(Enum(ActionEnum))
    reason: Mapped[str] = mapped_column(String)
    
    # Model breakdown as JSON
    model_scores: Mapped[dict] = mapped_column(JSON)
    
    # Original email info (simplified)
    sender: Mapped[str] = mapped_column(String)
    subject: Mapped[str] = mapped_column(String)
    body: Mapped[str] = mapped_column(String, nullable=True)
    urls: Mapped[list] = mapped_column(JSON, nullable=True)
