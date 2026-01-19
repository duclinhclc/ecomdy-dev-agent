"""
Scope Checker Module

Enforces agent scope boundaries:
- Check if tasks match agent scope
- Reject tasks outside agent capabilities
- Detect scope creep in outputs
- Log boundary violations
"""

import yaml
from typing import Dict, List, Optional, Any
from pathlib import Path


class ScopeChecker:
    """Enforces agent scope boundaries and detects violations."""
    
    def __init__(self, agent_registry_path: str = "agents/registry.yaml"):
        """
        Initialize ScopeChecker.
        
        Args:
            agent_registry_path: Path to agent registry YAML
        """
        self.registry_path = Path(agent_registry_path)
        self.agents = self._load_registry()
        self.violations_log: List[Dict] = []
    
    def _load_registry(self) -> Dict[str, Any]:
        """Load agent registry."""
        with open(self.registry_path, 'r') as f:
            registry = yaml.safe_load(f)
        return registry.get("agents", {})
    
    def check_task_in_scope(
        self,
        agent_id: str,
        task_description: str,
        task_type: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if a task is within an agent's scope.
        
        Args:
            agent_id: Agent identifier
            task_description: Task description
            task_type: Optional task type
        
        Returns:
            Tuple of (is_in_scope, violation_reason)
        """
        if agent_id not in self.agents:
            return (False, f"Unknown agent: {agent_id}")
        
        agent = self.agents[agent_id]
        forbidden = agent.get("scope", {}).get("forbidden", [])
        
        description_lower = task_description.lower()
        
        # Check forbidden activities
        for forbidden_activity in forbidden:
            if self._matches_forbidden_activity(description_lower, forbidden_activity):
                self._log_violation(
                    agent_id=agent_id,
                    task_description=task_description,
                    violation=forbidden_activity
                )
                return (False, f"Task involves forbidden activity: {forbidden_activity}")
        
        print(f"✓ Task is within {agent_id}'s scope")
        return (True, None)
    
    def _matches_forbidden_activity(self, description: str, forbidden: str) -> bool:
        """
        Check if description matches a forbidden activity.
        
        Args:
            description: Task description (lowercased)
            forbidden: Forbidden activity description
        
        Returns:
            True if match found
        """
        forbidden_lower = forbidden.lower()
        
        # Keyword mapping for forbidden activities
        forbidden_patterns = {
            "deploy": ["deploy", "deployment", "push to production"],
            "merge": ["merge", "git merge", "pull request merge"],
            "architecture": ["change architecture", "modify architecture", "redesign"],
            "code": ["write code", "implement code"],
            "test": ["write tests", "create tests"]
        }
        
        # Check if forbidden activity keywords appear in description
        for category, keywords in forbidden_patterns.items():
            if category in forbidden_lower:
                if any(kw in description for kw in keywords):
                    return True
        
        # Direct substring match
        if forbidden_lower in description:
            return True
        
        return False
    
    def check_output_scope(
        self,
        agent_id: str,
        output: Dict[str, Any],
        files_created: Optional[List[str]] = None,
        files_modified: Optional[List[str]] = None
    ) -> Tuple[bool, List[str]]:
        """
        Check if agent output respects scope boundaries.
        
        Args:
            agent_id: Agent identifier
            output: Agent output dictionary
            files_created: List of file paths created
            files_modified: List of file paths modified
        
        Returns:
            Tuple of (is_valid, list of violations)
        """
        if agent_id not in self.agents:
            return (False, [f"Unknown agent: {agent_id}"])
        
        agent = self.agents[agent_id]
        violations = []
        
        # Check file modifications
        if files_modified:
            violations.extend(
                self._check_file_scope(agent_id, agent, files_modified, "modified")
            )
        
        # Check file creations
        if files_created:
            violations.extend(
                self._check_file_scope(agent_id, agent, files_created, "created")
            )
        
        # Check for architecture modifications (special case)
        if "architecture" in str(files_modified):
            if agent_id != "architect":
                violations.append(
                    f"Agent {agent_id} cannot modify architecture files"
                )
        
        if violations:
            print(f"✗ Scope violations detected for {agent_id}:")
            for v in violations:
                print(f"  - {v}")
            return (False, violations)
        
        print(f"✓ {agent_id} output respects scope boundaries")
        return (True, [])
    
    def _check_file_scope(
        self,
        agent_id: str,
        agent: Dict,
        files: List[str],
        action: str
    ) -> List[str]:
        """
        Check if file operations are within scope.
        
        Args:
            agent_id: Agent identifier
            agent: Agent config dict
            files: List of file paths
            action: Action type ('created' or 'modified')
        
        Returns:
            List of violation messages
        """
        violations = []
        
        # Define file patterns for each agent type
        allowed_patterns = {
            "backend_developer": ["src/", "api/", "services/", "models/", "tests/test_"],
            "frontend_developer": ["src/components/", "src/pages/", "public/", "styles/"],
            "qa_engineer": ["tests/", "qa/"],
            "devops": ["deployment/", "docker", "k8s/", ".github/workflows/"],
            "documentation": ["docs/", "README", "api-docs/"]
        }
        
        patterns = allowed_patterns.get(agent_id, [])
        
        for file_path in files:
            if not any(pattern in file_path for pattern in patterns):
                violations.append(
                    f"{agent_id} {action} file outside scope: {file_path}"
                )
        
        return violations
    
    def _log_violation(
        self,
        agent_id: str,
        task_description: str,
        violation: str
    ) -> None:
        """
        Log a scope violation.
        
        Args:
            agent_id: Agent identifier
            task_description: Task description
            violation: Violation description
        """
        from datetime import datetime
        
        self.violations_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "agent_id": agent_id,
            "task_description": task_description,
            "violation": violation
        })
    
    def get_violations_log(self) -> List[Dict]:
        """
        Get all logged violations.
        
        Returns:
            List of violation dictionaries
        """
        return self.violations_log
    
    def get_agent_scope(self, agent_id: str) -> Dict[str, List[str]]:
        """
        Get agent's scope definition.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            Dictionary with responsibilities and forbidden activities
        """
        if agent_id not in self.agents:
            return {}
        
        scope = self.agents[agent_id].get("scope", {})
        return {
            "responsibilities": scope.get("responsibilities", []),
            "forbidden": scope.get("forbidden", [])
        }


# Import Tuple for type hints
from typing import Tuple


if __name__ == "__main__":
    # Example usage
    checker = ScopeChecker()
    
    print("=== Scope Checking Examples ===\n")
    
    # Test valid task
    print("Test 1: Valid backend task")
    is_valid, reason = checker.check_task_in_scope(
        agent_id="backend_developer",
        task_description="Implement user registration API endpoint"
    )
    print(f"Valid: {is_valid}\n")
    
    # Test forbidden task
    print("Test 2: Forbidden deployment task")
    is_valid, reason = checker.check_task_in_scope(
        agent_id="backend_developer",
        task_description="Deploy the application to production"
    )
    print(f"Valid: {is_valid}")
    if reason:
        print(f"Reason: {reason}\n")
    
    # Test output scope
    print("Test 3: Check output file scope")
    is_valid, violations = checker.check_output_scope(
        agent_id="backend_developer",
        output={},
        files_created=["src/api/auth.py", "tests/test_auth.py"],
        files_modified=["src/models/user.py"]
    )
    print(f"Valid: {is_valid}\n")
    
    # Test scope violation
    print("Test 4: Scope violation - backend modifying frontend")
    is_valid, violations = checker.check_output_scope(
        agent_id="backend_developer",
        output={},
        files_created=["src/components/Login.tsx"]
    )
    print(f"Valid: {is_valid}")
    if violations:
        print("Violations:")
        for v in violations:
            print(f"  - {v}")
    
    # Show violations log
    print("\n=== Violations Log ===\n")
    log = checker.get_violations_log()
    print(f"Total violations: {len(log)}")
