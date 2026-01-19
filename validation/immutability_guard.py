"""
Immutability Guard Module

Enforces immutability rules:
- Prevent architecture changes after approval
- Block modifications to completed tasks
- Enforce single-owner rule
- Detect merge conflicts
"""

import yaml
from datetime import datetime
from typing import Dict, Optional, Tuple
from pathlib import Path


class ImmutabilityGuard:
    """Enforces immutability rules for architecture and tasks."""
    
    def __init__(self, workspace_root: str = "workspace/sprints"):
        """
        Initialize ImmutabilityGuard.
        
        Args:
            workspace_root: Root directory for sprint workspaces
        """
        self.workspace_root = Path(workspace_root)
    
    def check_architecture_frozen(
        self,
        sprint_id: str,
        attempting_agent: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if sprint architecture is frozen (approved and immutable).
        
        Args:
            sprint_id: Sprint identifier
            attempting_agent: Agent attempting to modify architecture
        
        Returns:
            Tuple of (is_frozen, freeze_timestamp)
        """
        sprint_file = self.workspace_root / sprint_id / "sprint.yaml"
        
        if not sprint_file.exists():
            return (False, None)
        
        with open(sprint_file, 'r') as f:
            sprint = yaml.safe_load(f)
        
        is_approved = sprint.get("architecture_approved", False)
        freeze_time = sprint.get("architecture_frozen_at")
        
        if is_approved:
            print(f"✗ Architecture is frozen since {freeze_time}")
            if attempting_agent and attempting_agent != "architect":
                print(f"  Agent {attempting_agent} cannot modify frozen architecture")
            return (True, freeze_time)
        
        return (False, None)
    
    def approve_architecture(self, sprint_id: str) -> None:
        """
        Mark architecture as approved and frozen.
        
        Args:
            sprint_id: Sprint identifier
        """
        sprint_file = self.workspace_root / sprint_id / "sprint.yaml"
        
        with open(sprint_file, 'r') as f:
            sprint = yaml.safe_load(f)
        
        sprint["architecture_approved"] = True
        sprint["architecture_frozen_at"] = datetime.utcnow().isoformat()
        
        with open(sprint_file, 'w') as f:
            yaml.dump(sprint, f, default_flow_style=False)
        
        print(f"✓ Architecture approved and frozen for {sprint_id}")
        print(f"  No further architectural changes allowed")
    
    def check_task_locked(
        self,
        sprint_id: str,
        task_id: str,
        attempting_agent: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if task is locked by another agent.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            attempting_agent: Agent attempting to modify task
        
        Returns:
            Tuple of (is_locked, locked_by_agent)
        """
        state_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "state.yaml"
        )
        
        if not state_file.exists():
            return (False, None)
        
        with open(state_file, 'r') as f:
            state = yaml.safe_load(f)
        
        locked_by = state.get("locked_by")
        
        if locked_by and locked_by != attempting_agent:
            print(f"✗ Task {task_id} is locked by {locked_by}")
            print(f"  Agent {attempting_agent} cannot modify")
            return (True, locked_by)
        
        return (False, None)
    
    def check_task_completed(
        self,
        sprint_id: str,
        task_id: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if task is completed and immutable.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
        
        Returns:
            Tuple of (is_completed, completion_timestamp)
        """
        state_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "state.yaml"
        )
        
        if not state_file.exists():
            return (False, None)
        
        with open(state_file, 'r') as f:
            state = yaml.safe_load(f)
        
        status = state.get("status")
        completed_at = state.get("completed_at")
        
        if status == "completed":
            print(f"✗ Task {task_id} is completed and immutable")
            print(f"  Completed at: {completed_at}")
            return (True, completed_at)
        
        return (False, None)
    
    def validate_modification(
        self,
        sprint_id: str,
        file_path: str,
        agent_id: str
    ) -> Tuple[bool, List[str]]:
        """
        Validate that a modification request is allowed.
        
        Args:
            sprint_id: Sprint identifier
            file_path: Path to file being modified
            agent_id: Agent requesting modification
        
        Returns:
            Tuple of (is_allowed, list of violation messages)
        """
        violations = []
        
        # Check if modifying architecture
        if "architecture/" in file_path:
            is_frozen, freeze_time = self.check_architecture_frozen(sprint_id, agent_id)
            if is_frozen:
                violations.append(
                    f"Architecture frozen at {freeze_time}. Cannot modify {file_path}"
                )
        
        # Check if modifying completed task outputs
        if "tasks/" in file_path and "/outputs/" in file_path:
            # Extract task ID from path
            parts = Path(file_path).parts
            if "tasks" in parts:
                task_idx = parts.index("tasks")
                if task_idx + 1 < len(parts):
                    task_id = parts[task_idx + 1]
                    is_completed, completed_at = self.check_task_completed(
                        sprint_id, task_id
                    )
                    if is_completed:
                        violations.append(
                            f"Task {task_id} completed at {completed_at}. "
                            f"Cannot modify outputs."
                        )
        
        if violations:
            print(f"✗ Immutability violations detected:")
            for v in violations:
                print(f"  - {v}")
            return (False, violations)
        
        print(f"✓ Modification allowed: {file_path}")
        return (True, [])
    
    def lock_task(
        self,
        sprint_id: str,
        task_id: str,
        agent_id: str
    ) -> bool:
        """
        Lock a task for exclusive access by an agent.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            agent_id: Agent requesting lock
        
        Returns:
            True if lock acquired, False otherwise
        """
        state_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "state.yaml"
        )
        
        if not state_file.exists():
            print(f"✗ Task {task_id} does not exist")
            return False
        
        with open(state_file, 'r') as f:
            state = yaml.safe_load(f)
        
        # Check if already locked
        if state.get("locked_by") and state["locked_by"] != agent_id:
            print(f"✗ Task {task_id} already locked by {state['locked_by']}")
            return False
        
        # Acquire lock
        state["locked_by"] = agent_id
        state["locked_at"] = datetime.utcnow().isoformat()
        
        with open(state_file, 'w') as f:
            yaml.dump(state, f, default_flow_style=False)
        
        print(f"✓ Task {task_id} locked by {agent_id}")
        return True
    
    def unlock_task(
        self,
        sprint_id: str,
        task_id: str,
        agent_id: str
    ) -> bool:
        """
        Unlock a task.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            agent_id: Agent requesting unlock (must be lock owner)
        
        Returns:
            True if unlocked, False otherwise
        """
        state_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "state.yaml"
        )
        
        with open(state_file, 'r') as f:
            state = yaml.safe_load(f)
        
        # Verify lock ownership
        if state.get("locked_by") != agent_id:
            print(f"✗ Agent {agent_id} does not own lock for {task_id}")
            return False
        
        # Release lock
        state.pop("locked_by", None)
        state.pop("locked_at", None)
        
        with open(state_file, 'w') as f:
            yaml.dump(state, f, default_flow_style=False)
        
        print(f"✓ Task {task_id} unlocked")
        return True


if __name__ == "__main__":
    # Example usage
    from orchestration.sprint_manager import SprintManager
    
    # Create test sprint
    manager = SprintManager()
    sprint = manager.create_sprint(
        requirements="Test sprint for immutability",
        sprint_name="Test Sprint"
    )
    sprint_id = sprint["sprint_id"]
    
    guard = ImmutabilityGuard()
    
    print("\n=== Immutability Tests ===\n")
    
    # Test 1: Check unfrozen architecture
    print("Test 1: Check architecture (should be unfrozen)")
    is_frozen, _ = guard.check_architecture_frozen(sprint_id)
    print(f"Frozen: {is_frozen}\n")
    
    # Test 2: Approve architecture
    print("Test 2: Approve and freeze architecture")
    guard.approve_architecture(sprint_id)
    
    # Test 3: Check frozen architecture
    print("\nTest 3: Check architecture (should be frozen)")
    is_frozen, freeze_time = guard.check_architecture_frozen(sprint_id)
    print(f"Frozen: {is_frozen}\n")
    
    # Test 4: Validate modification
    print("Test 4: Attempt to modify frozen architecture")
    is_allowed, violations = guard.validate_modification(
        sprint_id=sprint_id,
        file_path=f"workspace/sprints/{sprint_id}/architecture/design.yaml",
        agent_id="backend_developer"
    )
    print(f"Allowed: {is_allowed}")
