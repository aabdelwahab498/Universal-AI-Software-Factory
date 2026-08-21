"""
Secrets Bridge (v0.16.0)
Secrets bridge integrating SecurityEngine v0.11 and Vault for environment secret injection.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# Ensure security engine can be imported
runtime_dir = Path(__file__).resolve().parent.parent / "factory-runtime"
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from security.security_engine import SecurityEngine
except ImportError:
    from factory_runtime.security.security_engine import SecurityEngine


class SecretsBridge:
    """
    Bridge injecting encrypted secrets into deployment pipelines.
    """

    def __init__(self, security_engine: Optional[SecurityEngine] = None):
        self.security_engine: SecurityEngine = security_engine or SecurityEngine()

    def get_secret(self, secret_name: str) -> Optional[str]:
        """Retrieves and decrypts a secret via SecurityEngine."""
        secret_rec = self.security_engine.secrets_manager.get_secret(secret_name)
        if secret_rec:
            return self.security_engine.secrets_manager.get_decrypted_value(secret_name)
        return None

    def inject_secrets(self, env_vars: Dict[str, str], secret_keys: List[str]) -> Dict[str, str]:
        """Injects decrypted secrets into an environment variables dictionary."""
        injected = dict(env_vars)
        for key in secret_keys:
            val = self.get_secret(key)
            if val:
                injected[key] = val
        return injected
