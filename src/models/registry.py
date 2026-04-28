import logging
from src.features.url_features import URLFeatureExtractor
from src.models.xgb_classifier import XGBoostClassifier
from src.models.ensemble import EnsembleModel
from src.api.schemas import EmailPayload
from config.settings import settings
import random
from src.features.feature_store import feature_store

logger = logging.getLogger(__name__)

class ModelRegistry:
    def __init__(self, use_mock: bool = None):
        self.use_mock = use_mock if use_mock is not None else settings.use_mock_models
        self.url_extractor = URLFeatureExtractor()
        # Initialize lazily to save memory if not needed
        self.nlp_extractor = None
        
        self.ensemble = EnsembleModel()
        
        if not self.use_mock:
            from src.features.nlp_features import NLPFeatureExtractor
            from src.models.url_sequence_model import URLSequenceModel
            from src.models.gnn_sender_graph import SenderGraphSAGE
            
            self.nlp_extractor = NLPFeatureExtractor()
            self.xgb_model = XGBoostClassifier(settings.xgb_model_path)
            self.url_model = URLSequenceModel()
            self.gnn_model = SenderGraphSAGE()
            # load weights...

    def analyze(self, payload: EmailPayload) -> dict:
        """Run full inference pipeline."""
        if self.use_mock:
            # Mock inference for immediate testing without 15 min training
            # Use deterministic randomness based on message_id
            random.seed(payload.message_id)
            bert_score = random.uniform(0.1, 0.95)
            url_score = random.uniform(0.1, 0.95) if payload.urls else 0.05
            xgb_score = random.uniform(0.1, 0.95)
            gnn_score = random.uniform(0.1, 0.95)
        else:
            # Full inference pipeline
            # 1. NLP Features (Cached)
            nlp_feats = feature_store.get_features("nlp", payload.message_id)
            if not nlp_feats:
                from src.features.nlp_features import NLPFeatureExtractor
                self.nlp_extractor = self.nlp_extractor or NLPFeatureExtractor()
                nlp_feats = self.nlp_extractor.extract_features(payload.subject, payload.body, payload.sender)
                feature_store.set_features("nlp", payload.message_id, nlp_feats)
            
            bert_score = nlp_feats['urgency_score'] * 0.5 + nlp_feats['brand_impersonation'] * 0.5
            
            # 2. URL Scores (Cached per URL)
            url_scores = []
            from src.models.url_sequence_model import char_to_index
            import torch
            
            for u in payload.urls:
                u_feats = feature_store.get_features("url_score", u)
                if u_feats:
                    score = u_feats["score"]
                else:
                    tensor = char_to_index(u)
                    with torch.no_grad():
                        score = self.url_model(tensor).item()
                        feature_store.set_features("url_score", u, {"score": score})
                url_scores.append(score)
            
            url_score = max(url_scores) if url_scores else 0.05
            
            # GNN score
            from src.models.gnn_sender_graph import build_dummy_graph
            x, edge_index = build_dummy_graph([30.0, 100.0, 0.8, 5.0]) # Dummy features for sender
            with torch.no_grad():
                gnn_score = self.gnn_model(x, edge_index).item()
                
            # XGB Score
            # Extract structured features ...
            xgb_score = 0.5 # placeholder
            
        scores = {
            'bert': bert_score,
            'url': url_score,
            'xgb': xgb_score,
            'gnn': gnn_score
        }
        
        threat_score = self.ensemble.predict(scores)
        
        return {
            "threat_score": threat_score,
            "model_scores": scores
        }

registry = ModelRegistry()
