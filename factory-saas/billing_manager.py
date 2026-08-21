"""
Billing Manager (v0.17.0)
Payment ledger, usage charge calculation, and credit balance manager.
"""

from typing import Dict, Any, List, Optional


class BillingManager:
    """
    Manages tenant account credit balances and billing ledgers.
    """

    def __init__(self):
        self.balances: Dict[str, float] = {}
        self.ledger: List[Dict[str, Any]] = []

    def get_balance(self, tenant_id: str) -> float:
        """Returns credit balance for a tenant."""
        return self.balances.get(tenant_id, 0.0)

    def add_credit(self, tenant_id: str, amount_usd: float) -> float:
        """Adds credit balance to a tenant account."""
        current = self.balances.get(tenant_id, 0.0)
        new_balance = current + amount_usd
        self.balances[tenant_id] = new_balance
        self.ledger.append({"tenant_id": tenant_id, "type": "CREDIT", "amount": amount_usd})
        return new_balance

    def deduct_charge(self, tenant_id: str, amount_usd: float) -> bool:
        """Deducts a charge from tenant balance."""
        current = self.balances.get(tenant_id, 0.0)
        self.balances[tenant_id] = current - amount_usd
        self.ledger.append({"tenant_id": tenant_id, "type": "CHARGE", "amount": amount_usd})
        return True
