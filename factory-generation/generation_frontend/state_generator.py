"""
State Generator (v0.19.0)
Generates client-side state store definitions (Zustand, Redux, Pinia).
"""

from typing import Dict, Any, List, Optional


class StateGenerator:
    """
    Generates state store modules.
    """

    def generate_zustand_store(self, store_name: str = "useUserStore") -> str:
        """Generates Zustand state store code string."""
        return f"""import {{ create }} from 'zustand';

interface UserState {{
  user: any | null;
  setUser: (user: any) => void;
}}

export const {store_name} = create<UserState>((set) => ({{
  user: null,
  setUser: (user) => set({{ user }}),
}}));
"""
