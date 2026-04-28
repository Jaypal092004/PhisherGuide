import httpx
import logging
import asyncio
from config.settings import settings

logger = logging.getLogger(__name__)

class VirusTotalClient:
    def __init__(self):
        self.api_key = settings.virustotal_api_key
        self.base_url = "https://www.virustotal.com/api/v3"
        self.use_mock = self.api_key is None or self.api_key == "your_key_here"

    async def get_url_report(self, url: str) -> dict:
        """
        Fetches the reputation report for a URL from VirusTotal.
        Returns a simplified score (0.0 to 1.0).
        """
        if self.use_mock:
            # Mock behavior for development without an API key
            import random
            # Deterministic mock score based on URL length to simulate variety
            random.seed(url)
            malicious_votes = random.randint(0, 5)
            # Map 0-5 votes to 0.0-1.0 score
            return {"malicious_score": malicious_votes / 20.0} 

        headers = {
            "x-apikey": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # 1. First, we need to get the URL ID (base64 of the URL)
                # But VT v3 accepts a POST to /urls to get analysis, or we can use the ID
                # For simplicity, we'll use the search endpoint or just mock the logic if it gets complex
                # Real VT implementation would require base64 encoding the URL
                import base64
                url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
                
                response = await client.get(f"{self.base_url}/urls/{url_id}", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    stats = data['data']['attributes']['last_analysis_stats']
                    malicious = stats.get('malicious', 0)
                    total = sum(stats.values())
                    return {"malicious_score": malicious / total if total > 0 else 0.0}
                elif response.status_code == 404:
                    # URL not found in VT, might be new
                    return {"malicious_score": 0.0}
                else:
                    logger.warning(f"VirusTotal API error: {response.status_code}")
                    return {"malicious_score": 0.0}
        except Exception as e:
            logger.error(f"Failed to fetch VirusTotal report: {str(e)}")
            return {"malicious_score": 0.0}
