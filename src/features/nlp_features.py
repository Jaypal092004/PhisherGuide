from transformers import DistilBertTokenizer, DistilBertModel
from typing import Dict, Any, List

class NLPFeatureExtractor:
    def __init__(self):
        # We use a smaller model for faster inference if CPU only
        from config.settings import settings
        import torch
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')
        self.model = DistilBertModel.from_pretrained('distilbert-base-uncased').to(self.device)
        self.model.eval()
        
        self.urgency_keywords = settings.urgency_keywords
        self.brands = settings.threat_brands

    def _get_urgency_score(self, text: str) -> float:
        text_lower = text.lower()
        matches = sum(1 for kw in self.urgency_keywords if kw in text_lower)
        return min(1.0, matches * 0.2)
        
    def _get_brand_impersonation(self, text: str, sender: str = "") -> float:
        text_lower = text.lower()
        sender_lower = sender.lower()
        
        # 1. Direct keyword match in body
        keyword_matches = sum(1 for b in self.brands if b in text_lower)
        
        # 2. Look-alike domain detection in sender
        import difflib
        impersonation_score = 0.0
        
        if sender_lower:
            sender_domain = sender_lower.split('@')[-1]
            for brand in self.brands:
                # Check if brand is in domain but domain is not the official one
                # e.g., security@paypal-verify.com or security@paypa1.com
                if brand in sender_domain and sender_domain != f"{brand}.com":
                    impersonation_score = 1.0
                    break
                
                # Check for fuzzy match (typosquatting)
                # e.g. paypa1.com vs paypal.com
                ratio = difflib.SequenceMatcher(None, brand, sender_domain.split('.')[0]).ratio()
                if 0.8 <= ratio < 1.0:
                    impersonation_score = 1.0
                    break

        return 1.0 if (keyword_matches > 0 or impersonation_score > 0.5) else 0.0

    def extract_features(self, subject: str, body: str, sender: str = "") -> Dict[str, Any]:
        """Extracts NLP features from email text."""
        combined_text = f"{subject} {body}"
        
        # 1. DistilBERT CLS embedding (768-dim)
        inputs = self.tokenizer(combined_text, return_tensors='pt', truncation=True, max_length=512, padding='max_length')
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use the CLS token representation (first token)
            cls_embedding = outputs.last_hidden_state[:, 0, :].cpu().numpy().tolist()[0]
            
        # 2. Urgency and brand scores
        urgency = self._get_urgency_score(combined_text)
        brand = self._get_brand_impersonation(combined_text, sender)
        
        return {
            "bert_embedding": cls_embedding,  # List of 768 floats
            "urgency_score": urgency,
            "brand_impersonation": brand,
            "subject_length": len(subject),
            "body_length": len(body)
        }
