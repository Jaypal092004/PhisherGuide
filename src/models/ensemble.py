from typing import Dict

class EnsembleModel:
    def __init__(self, weights: Dict[str, float] = None):
        # Default weights for the meta-learner
        from config.settings import settings
        self.weights = weights or {
            'bert': settings.ensemble_weight_bert,
            'url': settings.ensemble_weight_url,
            'xgb': settings.ensemble_weight_xgb,
            'gnn': settings.ensemble_weight_gnn
        }
        
        assert sum(self.weights.values()) == 1.0, "Weights must sum to 1.0"

    def predict(self, model_scores: Dict[str, float]) -> float:
        """
        Combines individual model scores into a final threat score.
        Scores should be between 0.0 and 1.0.
        Returns final score mapped to 0-100 scale.
        """
        final_score = 0.0
        for model_name, weight in self.weights.items():
            score = model_scores.get(model_name, 0.0)
            final_score += score * weight
            
        return final_score * 100.0
