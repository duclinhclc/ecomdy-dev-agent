"""
Task Router Module

Handles task routing logic:
- Match task type to agent capability
- Validate agent availability and scope
- Handle task dependencies and ordering
- Reject tasks that don't match any agent
"""

import yaml
from typing import Dict, List, Optional, Any
from pathlib import Path


class TaskRouter:
    """Routes tasks to appropriate agents based on capabilities and scope."""
    
    def __init__(self, agent_registry_path: str = "agents/registry.yaml"):
        """
        Initialize TaskRouter.
        
        Args:
            agent_registry_path: Path to agent registry YAML file
        """
        self.agent_registry_path = Path(agent_registry_path)
        self.agents = self._load_agent_registry()
    
    def _load_agent_registry(self) -> Dict[str, Any]:
        """Load agent registry from YAML file."""
        with open(self.agent_registry_path, 'r') as f:
            registry = yaml.safe_load(f)
        return registry.get("agents", {})
    
    def route_task(
        self,
        task_type: str,
        task_description: str,
        required_capabilities: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Determine which agent should handle a task.
        
        Args:
            task_type: Type of task (e.g., 'design', 'backend_implement', 'test')
            task_description: Task description for context
            required_capabilities: Optional list of required capabilities
        
        Returns:
            Agent ID if match found, None otherwise
        """
        # Task type to agent mapping
        task_type_mapping = {
            "requirements_analysis": "product_manager",
            "sprint_planning": "product_manager",
            "architecture_design": "architect",
            "system_design": "architect",
            "ux_design": "ux_designer",
            "user_research": "ux_designer",
            "wireframes": "ux_designer",
            "user_flows": "ux_designer",
            "ui_design": "ui_designer",
            "visual_design": "ui_designer",
            "mockups": "ui_designer",
            "design_system": "ui_designer",
            "backend_implement": "backend_developer",
            "api_implement": "backend_developer",
            "database_implement": "backend_developer",
            "frontend_implement": "frontend_developer",
            "ui_implement": "frontend_developer",
            "component_implement": "frontend_developer",
            "testing": "qa_engineer",
            "qa_validation": "qa_engineer",
            "integration_testing": "qa_engineer",
            "deployment_config": "devops",
            "infrastructure": "devops",
            "ci_cd": "devops",
            "code_review": "code_reviewer",
            "security_review": "code_reviewer",
            "documentation": "documentation",
            "api_docs": "documentation"
        }
        
        agent_id = task_type_mapping.get(task_type)
        
        if agent_id and agent_id in self.agents:
            print(f"✓ Routed '{task_type}' task to {agent_id}")
            return agent_id
        
        # Fallback: keyword matching
        agent_id = self._keyword_match(task_description)
        if agent_id:
            print(f"✓ Routed task to {agent_id} (keyword match)")
            return agent_id
        
        print(f"✗ No agent found for task type '{task_type}'")
        return None
    
    def _keyword_match(self, description: str) -> Optional[str]:
        """
        Match task to agent based on keywords in description.
        
        Args:
            description: Task description
        
        Returns:
            Agent ID if match found, None otherwise
        """
        description_lower = description.lower()
        
        # Keyword patterns for each agent
        patterns = {
            "architect": ["design", "architecture", "component", "system design", "api spec"],
            "ux_designer": ["ux", "user experience", "wireframe", "user flow", "persona", "journey map"],
            "ui_designer": ["ui", "visual design", "mockup", "design system", "color", "typography", "icon"],
            "backend_developer": ["api", "backend", "server", "database", "endpoint"],
            "frontend_developer": ["ui", "frontend", "react", "component", "page", "css"],
            "qa_engineer": ["test", "qa", "validate", "quality", "bug"],
            "devops": ["deploy", "docker", "kubernetes", "ci/cd", "infrastructure"],
            "code_reviewer": ["review", "security", "code quality"],
            "documentation": ["document", "readme", "api docs", "guide"]
        }
        
        for agent_id, keywords in patterns.items():
            if any(keyword in description_lower for keyword in keywords):
                return agent_id
        
        return None
    
    def validate_agent_scope(
        self,
        agent_id: str,
        task_description: str
    ) -> bool:
        """
        Validate that a task is within an agent's scope.
        
        Args:
            agent_id: Agent identifier
            task_description: Task description
        
        Returns:
            True if task is in scope, False otherwise
        """
        if agent_id not in self.agents:
            print(f"✗ Unknown agent: {agent_id}")
            return False
        
        agent = self.agents[agent_id]
        forbidden = agent.get("scope", {}).get("forbidden", [])
        
        description_lower = task_description.lower()
        
        # Check for forbidden activities
        forbidden_keywords = {
            "deploy to production": ["deploy", "production"],
            "merge code": ["merge", "git push"],
            "modify architecture": ["change architecture", "modify design"]
        }
        
        for activity, keywords in forbidden_keywords.items():
            if activity.lower() in " ".join(forbidden):
                if all(kw in description_lower for kw in keywords):
                    print(f"✗ Task involves forbidden activity: {activity}")
                    return False
        
        print(f"✓ Task is within {agent_id}'s scope")
        return True
    
    def get_agent_capabilities(self, agent_id: str) -> Dict[str, Any]:
        """
        Get agent capabilities and constraints.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            Agent capabilities dictionary
        """
        if agent_id not in self.agents:
            return {}
        
        agent = self.agents[agent_id]
        return {
            "id": agent_id,
            "role": agent.get("role"),
            "responsibilities": agent.get("scope", {}).get("responsibilities", []),
            "forbidden": agent.get("scope", {}).get("forbidden", []),
            "tools_allowed": agent.get("tools_allowed", []),
            "tools_forbidden": agent.get("tools_forbidden", [])
        }
    
    def check_task_dependencies(
        self,
        task_id: str,
        dependencies: List[str],
        completed_tasks: List[str]
    ) -> bool:
        """
        Check if all task dependencies are satisfied.
        
        Args:
            task_id: Task identifier
            dependencies: List of task IDs this task depends on
            completed_tasks: List of completed task IDs
        
        Returns:
            True if all dependencies satisfied, False otherwise
        """
        if not dependencies:
            print(f"✓ Task {task_id} has no dependencies")
            return True
        
        unsatisfied = [dep for dep in dependencies if dep not in completed_tasks]
        
        if unsatisfied:
            print(f"✗ Task {task_id} blocked by: {', '.join(unsatisfied)}")
            return False
        
        print(f"✓ All dependencies satisfied for {task_id}")
        return True
    
    def suggest_task_agent(self, task_title: str, task_description: str) -> str:
        """
        Suggest the best agent for a task based on title and description.
        
        Args:
            task_title: Task title
            task_description: Task description
        
        Returns:
            Suggested agent ID
        """
        # Combine title and description for analysis
        combined = f"{task_title} {task_description}".lower()
        
        # Score each agent
        scores = {}
        for agent_id, agent in self.agents.items():
            score = 0
            responsibilities = agent.get("scope", {}).get("responsibilities", [])
            
            for responsibility in responsibilities:
                resp_keywords = responsibility.lower().split()
                for keyword in resp_keywords:
                    if len(keyword) > 3 and keyword in combined:
                        score += 1
            
            scores[agent_id] = score
        
        # Return agent with highest score
        if scores:
            best_agent = max(scores, key=scores.get)
            if scores[best_agent] > 0:
                print(f"✓ Suggested agent: {best_agent} (score: {scores[best_agent]})")
                return best_agent
        
        # Default fallback
        print("⚠ Could not determine best agent, defaulting to backend_developer")
        return "backend_developer"


if __name__ == "__main__":
    # Example usage
    router = TaskRouter()
    
    # Route various task types
    print("=== Task Routing Examples ===\n")
    
    router.route_task(
        task_type="architecture_design",
        task_description="Design authentication system architecture"
    )
    
    router.route_task(
        task_type="backend_implement",
        task_description="Implement JWT authentication API endpoints"
    )
    
    router.route_task(
        task_type="frontend_implement",
        task_description="Create login and signup UI components"
    )
    
    print("\n=== Scope Validation ===\n")
    
    router.validate_agent_scope(
        agent_id="backend_developer",
        task_description="Implement user registration API"
    )
    
    router.validate_agent_scope(
        agent_id="backend_developer",
        task_description="Deploy to production and merge code"
    )
    
    print("\n=== Dependency Checking ===\n")
    
    router.check_task_dependencies(
        task_id="task-002",
        dependencies=["task-001"],
        completed_tasks=["task-001"]
    )
    
    router.check_task_dependencies(
        task_id="task-003",
        dependencies=["task-001", "task-002"],
        completed_tasks=["task-001"]
    )
