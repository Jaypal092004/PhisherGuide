import redis
import json
import logging
from typing import Optional, Dict, Any
from config.settings import settings

logger = logging.getLogger(__name__)

class FeatureStore:
    def __init__(self):
        self.redis_url = settings.redis_url
        self.client = None
        try:
            self.client = redis.from_url(self.redis_url, decode_responses=True)
            # Test connection
            self.client.ping()
            logger.info("Connected to Redis feature store.")
        except Exception as e:
            logger.warning(f"Could not connect to Redis: {str(e)}. Feature store disabled.")
            self.client = None

    def get_features(self, key_prefix: str, identifier: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached features for a given identifier."""
        if not self.client:
            return None
            
        try:
            data = self.client.get(f"{key_prefix}:{identifier}")
            if data:
                return json.loads(data)
        except Exception as e:
            logger.error(f"Redis get error: {str(e)}")
        return None

    def set_features(self, key_prefix: str, identifier: str, features: Dict[str, Any], ttl: int = 86400):
        """Cache extracted features with an expiration time (default 24h)."""
        if not self.client:
            return
            
        try:
            self.client.setex(
                f"{key_prefix}:{identifier}",
                ttl,
                json.dumps(features)
            )
        except Exception as e:
            logger.error(f"Redis set error: {str(e)}")

# Singleton instance
feature_store = FeatureStore()
