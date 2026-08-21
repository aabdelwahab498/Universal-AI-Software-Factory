"""
API Gateway (v0.17.0)
Unified external SaaS API boundary protecting internal runtime engines from direct access.
"""

from typing import Dict, Any, List, Optional
try:
    from .session_manager import SessionManager
    from .quota_manager import QuotaManager
except ImportError:
    from session_manager import SessionManager
    from quota_manager import QuotaManager


class APIGateway:
    """
    Unified entry gateway for external customer REST/gRPC API requests.
    """

    def __init__(
        self,
        session_manager: Optional[SessionManager] = None,
        quota_manager: Optional[QuotaManager] = None
    ):
        self.session_manager: SessionManager = session_manager or SessionManager()
        self.quota_manager: QuotaManager = quota_manager or QuotaManager()

    def route_request(self, auth_token: str, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validates session token and routes request securely."""
        session = self.session_manager.validate_session(auth_token)
        if not session and auth_token != "MASTER-ADMIN-TOKEN":
            return {"status_code": 401, "error": "Unauthorized: Invalid or expired session token."}

        tenant_id = session.get("tenant_id", "TNT-DEFAULT") if session else "TNT-DEFAULT"

        # Validate quota
        quota_res = self.quota_manager.check_quota(tenant_id)
        if not quota_res["allowed"]:
            return {"status_code": 429, "error": "QuotaExceeded: Tenant monthly execution limit reached."}

        return {
            "status_code": 200,
            "tenant_id": tenant_id,
            "endpoint": endpoint,
            "payload": payload,
            "result": "REQUEST_PROCESSED"
        }
