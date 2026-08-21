import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ReviewTicket:
    ticket_id: str
    artifact_name: str
    author_agent_id: str
    content_payload: Dict[str, Any]
    status: str = "PENDING_REVIEW"  # PENDING_REVIEW, QA_APPROVED, SECURITY_APPROVED, ARCHITECT_APPROVED, REJECTED
    reviews: List[Dict[str, Any]] = field(default_factory=list)

class ReviewEngine:
    """
    Coordinates multi-stage peer reviews across Implementers, QA, Security, and Architect agents.
    """
    def __init__(self):
        self._tickets: Dict[str, ReviewTicket] = {}

    def submit_for_review(
        self,
        artifact_name: str,
        author_agent_id: str,
        content_payload: Dict[str, Any]
    ) -> ReviewTicket:
        t_id = f"rev_{uuid.uuid4().hex[:8]}"
        ticket = ReviewTicket(
            ticket_id=t_id,
            artifact_name=artifact_name,
            author_agent_id=author_agent_id,
            content_payload=content_payload
        )
        self._tickets[t_id] = ticket
        return ticket

    def add_review(
        self,
        ticket_id: str,
        reviewer_agent_id: str,
        approved: bool,
        comments: str,
        review_type: str = "qa"  # qa, security, architect
    ) -> ReviewTicket:
        ticket = self._tickets.get(ticket_id)
        if not ticket:
            raise ValueError(f"Review ticket '{ticket_id}' not found")

        review_entry = {
            "reviewer": reviewer_agent_id,
            "approved": approved,
            "comments": comments,
            "type": review_type,
            "timestamp": time.time()
        }
        ticket.reviews.append(review_entry)

        if not approved:
            ticket.status = "REJECTED"
        else:
            if review_type == "qa":
                ticket.status = "QA_APPROVED"
            elif review_type == "security":
                ticket.status = "SECURITY_APPROVED"
            elif review_type == "architect":
                ticket.status = "ARCHITECT_APPROVED"

        return ticket
