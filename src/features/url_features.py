import math
import re
from urllib.parse import urlparse
from typing import Dict, Any

class URLFeatureExtractor:
    def __init__(self):
        from config.settings import settings
        self.suspicious_keywords = settings.suspicious_url_keywords
        self.ip_pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')

    def calculate_entropy(self, text: str) -> float:
        if not text:
            return 0.0
        entropy = 0.0
        for x in set(text):
            p_x = float(text.count(x)) / len(text)
            if p_x > 0:
                entropy += - p_x * math.log2(p_x)
        return entropy

    def extract_features(self, url: str) -> Dict[str, Any]:
        """Extracts 12 features from a given URL."""
        if not url.startswith('http'):
            url = 'http://' + url
            
        parsed = urlparse(url)
        domain = parsed.netloc
        path = parsed.path
        
        # Subdomains and domain features
        domain_parts = domain.split('.')
        num_dots = url.count('.')
        num_hyphens = url.count('-')
        num_subdomains = max(0, len(domain_parts) - 2) if not self.ip_pattern.search(domain) else 0
        
        features = {
            'length': len(url),
            'entropy': self.calculate_entropy(url),
            'num_dots': num_dots,
            'num_hyphens': num_hyphens,
            'num_subdomains': num_subdomains,
            'has_ip': 1 if self.ip_pattern.search(domain) else 0,
            'has_port': 1 if ':' in domain and not domain.startswith('[') else 0,
            'path_depth': path.count('/') if path else 0,
            'uses_https': 1 if parsed.scheme == 'https' else 0,
            'has_suspicious_keywords': 1 if any(kw in url.lower() for kw in self.suspicious_keywords) else 0,
            # categorical extractions
            'tld': domain_parts[-1] if len(domain_parts) > 1 else '',
            'domain_name': domain
        }
        
        return features
