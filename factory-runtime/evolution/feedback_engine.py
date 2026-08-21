from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class FeedbackSignal:
    source: str  # user, qa_review, security_finding, execution_metric
    feedback_type: str  # POSITIVE, NEGATIVE, SUGGESTION
    score: float
    comments: str

class FeedbackEngine:
    """
    Converts user feedback, QA reviews, and security findings into structured learning signals.
    """
    def process_feedback(
        self,
        source: str,
        feedback_type: str,
        score: float,
        comments: str
    ) -> FeedbackSignal:
        return FeedbackSignal(
            source=source,
            feedback_type=feedback_type,
            score=score,
            comments=comments
        )
