import xgboost as xgb
import numpy as np
import joblib
from typing import Dict, Any, List

class XGBoostClassifier:
    def __init__(self, model_path: str = None):
        self.model_path = model_path
        self.model = None
        if self.model_path:
            self.load()

    def train(self, X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray = None, y_val: np.ndarray = None):
        """Train the XGBoost classifier."""
        params = {
            'objective': 'binary:logistic',
            'eval_metric': ['logloss', 'auc'],
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'use_label_encoder': False
        }
        
        self.model = xgb.XGBClassifier(**params)
        
        eval_set = [(X_train, y_train)]
        if X_val is not None and y_val is not None:
            eval_set.append((X_val, y_val))
            
        self.model.fit(
            X_train, y_train,
            eval_set=eval_set,
            verbose=False
        )
        
    def predict_proba(self, features: Dict[str, Any], feature_names: List[str]) -> float:
        """Predict the probability of phishing given a feature dictionary."""
        if not self.model:
            raise ValueError("Model not loaded or trained.")
            
        # Convert dictionary to ordered numpy array
        x = np.array([[features.get(name, 0.0) for name in feature_names]])
        
        # predict_proba returns [[P(class 0), P(class 1)]]
        probs = self.model.predict_proba(x)
        return float(probs[0][1])

    def save(self, path: str):
        if self.model:
            joblib.dump(self.model, path)
            
    def load(self):
        self.model = joblib.load(self.model_path)
