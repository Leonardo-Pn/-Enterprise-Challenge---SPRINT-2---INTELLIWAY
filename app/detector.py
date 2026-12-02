from pathlib import Path
import os, joblib
from baselines.rules import score as rule_score

MODEL_PATH=os.getenv('MODEL_PATH','models/tfidf_v1.joblib')
try:
    MODEL=joblib.load(MODEL_PATH) if Path(MODEL_PATH).exists() else None
except Exception:
    MODEL=None
MODEL_VERSION='tfidf-logreg-v1'

def analyze(text: str):
    symbolic=rule_score(text)
    if MODEL is not None:
        prob=float(MODEL.predict_proba([text])[0][1])
        # Combined score keeps regex as a conservative secondary signal.
        risk=max(prob, min(1.0, 0.65*symbolic))
    else:
        risk=symbolic
    return risk, MODEL_VERSION if MODEL else 'rules-fallback-v1'

def score_with_baseline(text: str):
    """Return model probability and the API's combined score for audit evaluation."""
    symbolic=rule_score(text)
    if MODEL is None:
        return symbolic, symbolic, 'rules-fallback-v1'
    probability=float(MODEL.predict_proba([text])[0][1])
    return probability, max(probability, min(1.0, 0.65*symbolic)), MODEL_VERSION
