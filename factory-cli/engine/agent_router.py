from typing import List, Dict, Set

class AgentRouter:
    """
    Agent Routing Foundation.
    Maps software components, tech stack terms, and task descriptions to specialized AI agents.
    Does NOT execute LLMs, only provides deterministic agent mapping capabilities.
    """
    
    STACK_AGENT_MAP: Dict[str, str] = {
        # Frontend
        "react": "frontend-agent",
        "vue": "frontend-agent",
        "angular": "frontend-agent",
        "typescript": "frontend-agent",
        "javascript": "frontend-agent",
        "html": "frontend-agent",
        "css": "frontend-agent",
        "lovable": "frontend-agent",
        "frontend": "frontend-agent",
        "ui": "frontend-agent",

        # Backend
        "asp.net core": "backend-agent",
        "c#": "backend-agent",
        ".net": "backend-agent",
        "ef core": "backend-agent",
        "node": "backend-agent",
        "express": "backend-agent",
        "backend": "backend-agent",
        "api": "backend-agent",

        # Database
        "sql": "database-agent",
        "postgresql": "database-agent",
        "sqlserver": "database-agent",
        "migrations": "database-agent",
        "database": "database-agent",
        "db": "database-agent",
        "redis": "database-agent",

        # AI
        "python": "ai-agent",
        "fastapi": "ai-agent",
        "langchain": "ai-agent",
        "llamaindex": "ai-agent",
        "rag": "ai-agent",
        "vector db": "ai-agent",
        "ai": "ai-agent",

        # Mobile
        "flutter": "flutter-agent",
        "dart": "flutter-agent",
        "mobile": "flutter-agent",

        # Security
        "security": "security-agent",
        "auth": "security-agent",
        "oauth": "security-agent",
        "owasp": "security-agent",

        # Quality Assurance
        "qa": "qa-agent",
        "tests": "qa-agent",
        "testing": "qa-agent",

        # Architecture
        "architecture": "architect-agent",
        "design": "architect-agent"
    }

    @classmethod
    def route_stack(cls, stack_items: List[str]) -> List[str]:
        assigned: Set[str] = set()
        for item in stack_items:
            key = item.strip().lower()
            if key in cls.STACK_AGENT_MAP:
                assigned.add(cls.STACK_AGENT_MAP[key])
            else:
                # Substring matching fallback
                for stack_key, agent_name in cls.STACK_AGENT_MAP.items():
                    if stack_key in key:
                        assigned.add(agent_name)
                        break
        return sorted(list(assigned))

    @classmethod
    def route_task(cls, task_description: str) -> List[str]:
        assigned: Set[str] = set()
        desc_lower = task_description.lower()
        for keyword, agent_name in cls.STACK_AGENT_MAP.items():
            if keyword in desc_lower:
                assigned.add(agent_name)
        
        if not assigned:
            # Default to orchestrator and architect for ambiguous tasks
            assigned.add("factory-orchestrator-agent")
            assigned.add("architect-agent")
            
        return sorted(list(assigned))
