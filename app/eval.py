
from typing import Dict, Any

def score(result: Dict[str, Any]) -> Dict[str, float]:
    # Placeholder: always returns decent baseline
    return {
        "schema_correctness": 0.85,
        "performance": 0.75,
        "safety_reliability": 0.9,
        "explainability": 0.8
    }
