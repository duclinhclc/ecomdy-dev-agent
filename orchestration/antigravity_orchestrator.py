"""
Antigravity Orchestrator

Main orchestration engine that coordinates agent execution.

Responsibilities:
- Context injection from workspace files
- Tool routing based on permissions
- State management and transitions
- Output validation against contracts
- Coordination and sequencing
- Replay from checkpoints
"""

import sys
import yaml
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

# Import framework modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestration.sprint_manager import SprintManager
from orchestration.task_router import TaskRouter
from orchestration.dependency_graph import DependencyGraph
from validation.contract_validator import ContractValidator
from validation.scope_checker import ScopeChecker
from validation.immutability_guard import ImmutabilityGuard


class AntigravityOrchestrator:
    """
    Main orchestration engine for the multi-agent framework.
    
    Coordinates agent execution, validates outputs, manages state,
    and ensures deterministic, replayable workflow execution.
    """
    
    def __init__(
        self,
        workspace_root: str = "workspace/sprints",
        agent_registry: str = "agents/registry.yaml",
        checkpoint_frequency: int = 5
    ):
        """
        Initialize Antigravity Orchestrator.
        
        Args:
            workspace_root: Root directory for sprint workspaces
            agent_registry: Path to agent registry YAML
            checkpoint_frequency: Create checkpoint every N tasks
        """
        self.workspace_root = Path(workspace_root)
        self.checkpoint_frequency = checkpoint_frequency
        
        # Initialize components
        self.sprint_manager = SprintManager(str(self.workspace_root))
        self.task_router = TaskRouter(agent_registry)
        self.contract_validator = ContractValidator()
        self.scope_checker = ScopeChecker(agent_registry)
        self.immutability_guard = ImmutabilityGuard(str(self.workspace_root))
        
        print("✓ Antigravity Orchestrator initialized")
    
    def execute_sprint(
        self,
        sprint_id: str,
        auto_approve_architecture: bool = False
    ) -> Dict[str, Any]:
        """
        Execute an entire sprint from start to finish.
        
        Args:
            sprint_id: Sprint identifier
            auto_approve_architecture: Auto-approve architecture (for testing)
        
        Returns:
            Sprint execution summary
        """
        print(f"\n{'='*60}")
        print(f"EXECUTING SPRINT: {sprint_id}")
        print(f"{'='*60}\n")
        
        # Load sprint configuration
        sprint_file = self.workspace_root / sprint_id / "sprint.yaml"
        with open(sprint_file, 'r') as f:
            sprint = yaml.safe_load(f)
        
        # Build dependency graph
        dep_graph = self._build_dependency_graph(sprint)
        
        print(dep_graph.visualize())
        print()
        
        # Get execution layers
        execution_layers = dep_graph.topological_sort()
        
        # Execute tasks layer by layer
        completed_tasks = []
        failed_tasks = []
        
        for layer_idx, layer in enumerate(execution_layers):
            print(f"\n--- Executing Layer {layer_idx + 1} ---")
            print(f"Tasks: {', '.join(layer)}\n")
            
            for task_id in layer:
                result = self.execute_task(sprint_id, task_id)
                
                if result["status"] == "completed":
                    completed_tasks.append(task_id)
                else:
                    failed_tasks.append(task_id)
                    print(f"⚠ Task {task_id} failed, continuing...")
                
                # Create checkpoint if needed
                if len(completed_tasks) % self.checkpoint_frequency == 0:
                    self._create_checkpoint(sprint_id, completed_tasks)
        
        # Generate summary
        summary = {
            "sprint_id": sprint_id,
            "total_tasks": len(dep_graph.tasks),
            "completed": len(completed_tasks),
            "failed": len(failed_tasks),
            "completion_time": datetime.utcnow().isoformat()
        }
        
        print(f"\n{'='*60}")
        print(f"SPRINT EXECUTION COMPLETE")
        print(f"{'='*60}")
        print(f"Completed: {len(completed_tasks)}/{len(dep_graph.tasks)}")
        print(f"Failed: {len(failed_tasks)}")
        print()
        
        return summary
    
    def execute_task(
        self,
        sprint_id: str,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Execute a single task with an agent.
        
        This is the core orchestration logic:
        1. Load task assignment
        2. Validate scope and dependencies
        3. Build context
        4. Execute agent (simulated)
        5. Validate output
        6. Update state
        
        Args:
            sprint_id: Sprint identifier
            task_id: Task identifier
        
        Returns:
            Task execution result
        """
        print(f"\n→ Executing {task_id}...")
        
        # Load task assignment
        assignment = self._load_task_assignment(sprint_id, task_id)
        agent_id = assignment["assigned_agent"]
        
        # Step 1: Validate scope
        is_in_scope, violation = self.scope_checker.check_task_in_scope(
            agent_id=agent_id,
            task_description=assignment["description"]
        )
        
        if not is_in_scope:
            print(f"✗ Task rejected: {violation}")
            return {"status": "failed", "reason": "scope_violation"}
        
        # Step 2: Check immutability constraints
        is_locked, locked_by = self.immutability_guard.check_task_locked(
            sprint_id, task_id, agent_id
        )
        
        # Step 3: Acquire lock
        if not self.immutability_guard.lock_task(sprint_id, task_id, agent_id):
            return {"status": "failed", "reason": "cannot_acquire_lock"}
        
        # Step 4: Transition to in-progress
        self.sprint_manager.transition_state(
            sprint_id, task_id, "in-progress"
        )
        
        # Step 5: Build context
        context = self._build_context(sprint_id, task_id, assignment)
        
        # Step 6: Execute agent (SIMULATED for this framework implementation)
        # In production, this would invoke the actual LLM with tools
        agent_output = self._simulate_agent_execution(
            agent_id, task_id, context
        )
        
        # Step 7: Validate output
        is_valid, errors = self.contract_validator.validate(
            agent_id, agent_output
        )
        
        if not is_valid:
            print(f"✗ Output validation failed: {errors}")
            self.sprint_manager.transition_state(
                sprint_id, task_id, "failed",
                metadata={"validation_errors": errors}
            )
            return {"status": "failed", "reason": "validation_failed", "errors": errors}
        
        # Step 8: Persist output
        self._persist_output(sprint_id, task_id, agent_output)
        
        # Step 9: Transition to completed
        self.sprint_manager.transition_state(
            sprint_id, task_id, "completed"
        )
        
        # Step 10: Release lock
        self.immutability_guard.unlock_task(sprint_id, task_id, agent_id)
        
        print(f"✓ Task {task_id} completed successfully")
        
        return {
            "status": "completed",
            "task_id": task_id,
            "agent_id": agent_id,
            "output": agent_output
        }
    
    def _build_dependency_graph(self, sprint: Dict) -> DependencyGraph:
        """Build dependency graph from sprint tasks."""
        graph = DependencyGraph()
        
        for task in sprint.get("tasks", []):
            graph.add_task(
                task_id=task["id"],
                dependencies=task.get("depends_on", []),
                metadata={"agent": task["agent"]}
            )
        
        return graph
    
    def _load_task_assignment(self, sprint_id: str, task_id: str) -> Dict:
        """Load task assignment from workspace."""
        assignment_file = (
            self.workspace_root / sprint_id / "tasks" / task_id / "assignment.yaml"
        )
        
        with open(assignment_file, 'r') as f:
            return yaml.safe_load(f)
    
    def _build_context(
        self,
        sprint_id: str,
        task_id: str,
        assignment: Dict
    ) -> Dict[str, Any]:
        """
        Build context for agent execution.
        
        This assembles all relevant information the agent needs:
        - Task assignment
        - Architecture spec (if frozen)
        - Dependencies outputs
        - Constraints
        """
        context = {
            "task": assignment,
            "sprint_id": sprint_id,
            "architecture": None,
            "dependencies": [],
            "constraints": assignment.get("constraints", [])
        }
        
        # Load architecture if available
        arch_file = self.workspace_root / sprint_id / "architecture" / "design.yaml"
        if arch_file.exists():
            with open(arch_file, 'r') as f:
                context["architecture"] = yaml.safe_load(f)
        
        # Load dependency outputs
        for dep_id in assignment.get("dependencies", []):
            dep_output_file = (
                self.workspace_root / sprint_id / "tasks" /
                dep_id / "outputs" / "summary.yaml"
            )
            if dep_output_file.exists():
                with open(dep_output_file, 'r') as f:
                    context["dependencies"].append({
                        "task_id": dep_id,
                        "output": yaml.safe_load(f)
                    })
        
        return context
    
    def _simulate_agent_execution(
        self,
        agent_id: str,
        task_id: str,
        context: Dict
    ) -> Dict[str, Any]:
        """
        Simulate agent execution.
        
        In production, this would:
        1. Format context into agent prompt
        2. Provide agent with authorized tools
        3. Execute LLM with tools
        4. Return structured output
        
        For this framework implementation, we return mock output
        that conforms to the agent's contract.
        """
        print(f"  [Simulated] Executing {agent_id} with context...")
        
        # Return mock output based on agent type
        mock_outputs = {
            "product_manager": {
                "sprint_id": context["sprint_id"],
                "sprint_name": "Mock Sprint",
                "goals": ["Goal 1", "Goal 2"],
                "success_criteria": ["Criteria 1"],
                "tasks": [],
                "agent_metadata": {
                    "agent_id": "product_manager",
                    "execution_time": 5.0,
                    "status": "completed"
                }
            },
            "architect": {
                "sprint_id": context["sprint_id"],
                "architecture_version": "v1.0.0",
                "components": [
                    {
                        "name": "MockComponent",
                        "type": "backend",
                        "responsibilities": ["Handle requests"]
                    }
                ],
                "data_models": {},
                "agent_metadata": {
                    "agent_id": "architect",
                    "execution_time": 10.0,
                    "status": "completed"
                }
            }
        }
        
        return mock_outputs.get(agent_id, {
            "task_id": task_id,
            "agent_id": agent_id,
            "status": "completed",
            "files_created": [],
            "files_modified": [],
            "tests_written": [],
            "architecture_compliance": {
                "compliant": True,
                "deviations": []
            },
            "agent_metadata": {
                "agent_id": agent_id,
                "execution_time": 7.5,
                "status": "completed"
            }
        })
    
    def _persist_output(
        self,
        sprint_id: str,
        task_id: str,
        output: Dict
    ) -> None:
        """Persist agent output to workspace."""
        output_dir = (
            self.workspace_root / sprint_id / "tasks" / task_id / "outputs"
        )
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = output_dir / "summary.yaml"
        with open(output_file, 'w') as f:
            yaml.dump(output, f, default_flow_style=False)
    
    def _create_checkpoint(
        self,
        sprint_id: str,
        completed_tasks: List[str]
    ) -> None:
        """Create checkpoint for replay."""
        checkpoint_dir = self.workspace_root / sprint_id / "checkpoints"
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        checkpoint_id = f"checkpoint-{len(completed_tasks):03d}"
        checkpoint_file = checkpoint_dir / f"{checkpoint_id}.json"
        
        checkpoint_data = {
            "checkpoint_id": checkpoint_id,
            "timestamp": datetime.utcnow().isoformat(),
            "completed_tasks": completed_tasks
        }
        
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
        
        print(f"  ✓ Checkpoint created: {checkpoint_id}")


if __name__ == "__main__":
    # Example usage
    orchestrator = AntigravityOrchestrator()
    
    # Create a test sprint
    print("Creating test sprint...")
    sprint = orchestrator.sprint_manager.create_sprint(
        requirements="Build authentication system",
        sprint_name="Auth Sprint"
    )
    sprint_id = sprint["sprint_id"]
    
    # Manually add tasks for demonstration
    print("\nAdding tasks...")
    
    orchestrator.sprint_manager.assign_task(
        sprint_id=sprint_id,
        task_id="task-001",
        title="Design architecture",
        description="Design the authentication system architecture",
        assigned_agent="architect",
        priority="high"
    )
    
    orchestrator.sprint_manager.assign_task(
        sprint_id=sprint_id,
        task_id="task-002",
        title="Implement backend",
        description="Implement authentication API",
        assigned_agent="backend_developer",
        dependencies=["task-001"],
        priority="high"
    )
    
    # Update sprint.yaml with tasks
    sprint_file = orchestrator.workspace_root / sprint_id / "sprint.yaml"
    with open(sprint_file, 'r') as f:
        sprint_data = yaml.safe_load(f)
    
    sprint_data["tasks"] = [
        {"id": "task-001", "agent": "architect", "status": "pending", "depends_on": []},
        {"id": "task-002", "agent": "backend_developer", "status": "pending", "depends_on": ["task-001"]}
    ]
    
    with open(sprint_file, 'w') as f:
        yaml.dump(sprint_data, f, default_flow_style=False)
    
    # Execute sprint
    print("\n" + "="*60)
    print("EXECUTING SPRINT")
    print("="*60)
    
    result = orchestrator.execute_sprint(sprint_id)
    
    print("\nFinal result:")
    print(json.dumps(result, indent=2))
