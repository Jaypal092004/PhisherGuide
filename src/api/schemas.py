from pydantic import BaseModel, Field
from typing import Dict, Optional, List

class EmailPayload(BaseModel):
    message_id: str = Field(..., description="Unique identifier for the email")
    sender: str = Field(..., description="Email sender address")
    recipient: str = Field(..., description="Email recipient address")
    subject: str = Field(default="", description="Email subject line")
    body: str = Field(default="", description="Email body text content")
    html_body: Optional[str] = Field(default=None, description="Email HTML content")
    urls: List[str] = Field(default_factory=list, description="Extracted URLs")
    
class AnalysisResponse(BaseModel):
    message_id: str
    threat_score: float
    verdict: str
    action: str
    reason: str
    model_scores: Dict[str, float]
