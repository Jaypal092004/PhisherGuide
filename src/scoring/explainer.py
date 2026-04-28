import shap
import numpy as np
from typing import Dict, Any, List

class ModelExplainer:
    def __init__(self, model):
        self.model = model
        # Try to initialize TreeExplainer if model is tree-based
        try:
            self.explainer = shap.TreeExplainer(self.model)
        except Exception:
            self.explainer = None

    def explain(self, features: Dict[str, Any], feature_names: List[str]) -> Dict[str, float]:
        """
        Returns SHAP values for the given features to explain the prediction.
        """
        if not self.explainer:
            return {}
            
        x = np.array([[features.get(name, 0.0) for name in feature_names]])
        
        try:
            shap_values = self.explainer.shap_values(x)
            
            # Map values back to feature names
            explanation = {}
            # shap_values could be a list for multi-class, or array for binary
            vals = shap_values[0] if isinstance(shap_values, list) else shap_values[0]
            
            for i, name in enumerate(feature_names):
                explanation[name] = float(vals[i])
                
            # Sort by absolute impact
            sorted_explanation = {k: v for k, v in sorted(explanation.items(), key=lambda item: abs(item[1]), reverse=True)}
            return sorted_explanation
            
        except Exception as e:
            # Fallback if SHAP fails
            return {"error": str(e)}
