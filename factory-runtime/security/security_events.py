from typing import Dict, Any

class SecurityEventsHelper:
    """
    Helper for formatting security telemetry event payloads.
    """
    @staticmethod
    def format_threat_payload(entity_id: str, threat_type: str, severity: str) -> Dict[str, Any]:
        return {
            "entity_id": entity_id,
            "threat_type": threat_type,
            "severity": severity
        }
