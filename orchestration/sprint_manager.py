"""
Sprint Manager Module

Handles sprint lifecycle management:
- Create sprint from requirements
- Assign tasks to agents
- Validate task completion
- Transition sprint states
- Archive completed sprints
"""

import os
import yaml
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path


class SprintManager:
    """Manages the lifecycle of sprints in the multi-agent framework."""
    
    def __init__(self, workspace_root: str = "workspace/sprints"):
        """
        Initialize SprintManager.
        
        Args:
            workspace_root: Root directory for sprint workspaces
        """
        self.workspace_root = Path(workspace_root)
        self.workspace_root.mkdir(parents=True, exist_ok=True)
    
    def create_sprint(
        self,
        requirements: str,
        sprint_name: str,
        sprint_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new sprint from requirements.
        
        This delegates to the Product Manager agent to parse requirements
        and generate the sprint plan.
        
        Args:
            requirements: Natural language requirements
            sprint_name: Human-readable sprint name
            sprint_id: Optional sprint ID (auto-generated if not provided)
        
        Returns:
            Sprint metadata dictionary
        """
        if sprint_id is None:
            sprint_id = self._generate_sprint_id()
        
        sprint_dir = self.workspace_root / sprint_id
        sprint_dir.mkdir(parents=True, exist_ok=True)
        
        # Create sprint structure
        (sprint_dir / "architecture").mkdir(exist_ok=True)
        (sprint_dir / "tasks").mkdir(exist_ok=True)
        (sprint_dir / "deliverables").mkdir(exist_ok=True)
        
        # Create initial sprint.yaml
        sprint_data = {
            "sprint_id": sprint_id,
            "name": sprint_name,
            "requirements": requirements,
            "goals": [],  # Will be filled by PM agent
            "success_criteria": [],  # Will be filled by PM agent
            "tasks": [],
            "created_at": datetime.utcnow().isoformat(),
            "architecture_approved": False,
            "status": "planning"
        }
        
        sprint_file = sprint_dir / "sprint.yaml"
        with open(sprint_file, 'w') as f:
            yaml.dump(sprint_data, f, default_flow_style=False)
        
        print(f"✓ Created sprint {sprint_id} at {sprint_dir}")
        print(f"  Status: planning")
        print(f"  Next step: Product Manager agent should process requirements")
        
        return sprint_data
    
    def assign_task(
        self,
        sprint_id: str,
        task_id: str,
        title: str,
        description: str,
        assigned_agent: str,
        dependencies: Optional[List[str]] = None,
        priority: str = "medium",
        expected_outputs: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Assign a task to an agent.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            title: Task title
            description: Task description
            assigned_agent: Agent ID to assign task to
            dependencies: List of task IDs this depends on
            priority: Task priority (high, medium, low)
            expected_outputs: Expected output specifications
        
        Returns:
            Task assignment dictionary
        """
        sprint_dir = self.workspace_root / sprint_id
        task_dir = sprint_dir / "tasks" / task_id
        task_dir.mkdir(parents=True, exist_ok=True)
        
        # Create task subdirectories
        (task_dir / "inputs").mkdir(exist_ok=True)
        (task_dir / "outputs").mkdir(exist_ok=True)
        
        # Create task assignment
        assignment = {
            "task_id": task_id,
            "sprint_id": sprint_id,
            "title": title,
            "description": description,
            "assigned_agent": assigned_agent,
            "dependencies": dependencies or [],
            "priority": priority,
            "expected_outputs": expected_outputs or [],
            "status": "pending",
            "created_at": datetime.utcnow().isoformat()
        }
        
        assignment_file = task_dir / "assignment.yaml"
        with open(assignment_file, 'w') as f:
            yaml.dump(assignment, f, default_flow_style=False)
        
        # Create initial task state
        state = {
            "task_id": task_id,
            "status": "pending",
            "assigned_to": assigned_agent,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "attempts": 0,
            "checkpoints": []
        }
        
        state_file = task_dir / "state.yaml"
        with open(state_file, 'w') as f:
            yaml.dump(state, f, default_flow_style=False)
        
        print(f"✓ Assigned {task_id} to {assigned_agent}")
        print(f"  Priority: {priority}")
        print(f"  Dependencies: {len(dependencies or [])}")
        
        return assignment
    
    def validate_task_completion(
        self,
        sprint_id: str,
        task_id: str,
        output: Dict[str, Any]
    ) -> bool:
        """
        Validate that a task's output meets requirements.
        
        This is called by the orchestrator after an agent completes a task.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            output: Agent output to validate
        
        Returns:
            True if validation passes, False otherwise
        """
        # This would integrate with contract_validator.py
        # For now, basic check
        required_fields = ["task_id", "agent_id", "status"]
        
        for field in required_fields:
            if field not in output:
                print(f"✗ Validation failed: missing field '{field}'")
                return False
        
        if output["status"] not in ["completed", "failed", "blocked"]:
            print(f"✗ Validation failed: invalid status '{output['status']}'")
            return False
        
        print(f"✓ Task {task_id} output validated")
        return True
    
    def transition_state(
        self,
        sprint_id: str,
        task_id: str,
        new_status: str,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Transition a task to a new state.
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
            new_status: New status (pending, in-progress, completed, failed, blocked)
            metadata: Additional metadata to store
        """
        state_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "state.yaml"
        )
        
        with open(state_file, 'r') as f:
            state = yaml.safe_load(f)
        
        old_status = state["status"]
        state["status"] = new_status
        state["updated_at"] = datetime.utcnow().isoformat()
        
        # Track state-specific timestamps
        if new_status == "in-progress" and "started_at" not in state:
            state["started_at"] = datetime.utcnow().isoformat()
            state["locked_at"] = datetime.utcnow().isoformat()
            state["locked_by"] = state["assigned_to"]
        elif new_status in ["completed", "failed"]:
            state["completed_at"] = datetime.utcnow().isoformat()
            state.pop("locked_at", None)
            state.pop("locked_by", None)
        
        if metadata:
            state.update(metadata)
        
        with open(state_file, 'w') as f:
            yaml.dump(state, f, default_flow_style=False)
        
        print(f"✓ Task {task_id}: {old_status} → {new_status}")
    
    def archive_sprint(self, sprint_id: str) -> None:
        """
        Archive a completed sprint.
        
        Args:
            sprint_id: Sprint identifier
        """
        sprint_dir = self.workspace_root / sprint_id
        sprint_file = sprint_dir / "sprint.yaml"
        
        with open(sprint_file, 'r') as f:
            sprint = yaml.safe_load(f)
        
        sprint["status"] = "completed"
        sprint["completed_at"] = datetime.utcnow().isoformat()
        
        with open(sprint_file, 'w') as f:
            yaml.dump(sprint, f, default_flow_style=False)
        
        print(f"✓ Archived sprint {sprint_id}")
        print(f"  Deliverables: {sprint_dir / 'deliverables'}")
    
    def get_sprint_status(self, sprint_id: str) -> Dict[str, Any]:
        """
        Get current sprint status.
        
        Args:
            sprint_id: Sprint identifier
        
        Returns:
            Sprint status summary
        """
        sprint_file = self.workspace_root / sprint_id / "sprint.yaml"
        
        with open(sprint_file, 'r') as f:
            sprint = yaml.safe_load(f)
        
        tasks_dir = self.workspace_root / sprint_id / "tasks"
        task_statuses = {}
        
        if tasks_dir.exists():
            for task_dir in tasks_dir.iterdir():
                if task_dir.is_dir():
                    state_file = task_dir / "state.yaml"
                    if state_file.exists():
                        with open(state_file, 'r') as f:
                            state = yaml.safe_load(f)
                            task_statuses[state["task_id"]] = state["status"]
        
        return {
            "sprint_id": sprint["sprint_id"],
            "name": sprint["name"],
            "status": sprint["status"],
            "architecture_approved": sprint.get("architecture_approved", False),
            "task_statuses": task_statuses,
            "total_tasks": len(task_statuses),
            "completed_tasks": sum(1 for s in task_statuses.values() if s == "completed"),
            "failed_tasks": sum(1 for s in task_statuses.values() if s == "failed"),
            "in_progress_tasks": sum(1 for s in task_statuses.values() if s == "in-progress")
        }
    
    def _generate_sprint_id(self) -> str:
        """Generate a unique sprint ID."""
        existing_sprints = list(self.workspace_root.glob("sprint-*"))
        if not existing_sprints:
            return "sprint-001"
        
        max_num = max(
            int(s.name.split("-")[1])
            for s in existing_sprints
            if s.name.split("-")[1].isdigit()
        )
        return f"sprint-{max_num + 1:03d}"


if __name__ == "__main__":
    # Example usage
    manager = SprintManager()
    
    # Create a sprint
    sprint = manager.create_sprint(
        requirements="Add user authentication with JWT",
        sprint_name="User Authentication"
    )
    
    print(f"\nSprint created: {sprint['sprint_id']}")
    
    # Assign a task
    task = manager.assign_task(
        sprint_id=sprint["sprint_id"],
        task_id="task-001",
        title="Design authentication architecture",
        description="Design the authentication system architecture including JWT, password hashing, and session management",
        assigned_agent="architect",
        priority="high"
    )
    
    print(f"\nTask assigned: {task['task_id']}")
    
    # Get sprint status
    status = manager.get_sprint_status(sprint["sprint_id"])
    print(f"\nSprint Status:")
    print(f"  Total tasks: {status['total_tasks']}")
    print(f"  Completed: {status['completed_tasks']}")
    print(f"  In progress: {status['in_progress_tasks']}")
