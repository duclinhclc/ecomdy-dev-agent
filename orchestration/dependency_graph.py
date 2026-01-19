"""
Dependency Graph Module

Handles task dependency resolution:
- Build task dependency DAG
- Determine execution order
- Detect circular dependencies
- Parallelize independent tasks
"""

from typing import Dict, List, Set, Optional, Tuple
from collections import defaultdict, deque


class DependencyGraph:
    """Manages task dependencies and execution ordering."""
    
    def __init__(self):
        """Initialize DependencyGraph."""
        self.graph: Dict[str, List[str]] = defaultdict(list)
        self.in_degree: Dict[str, int] = defaultdict(int)
        self.tasks: Dict[str, Dict] = {}
    
    def add_task(
        self,
        task_id: str,
        dependencies: Optional[List[str]] = None,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Add a task to the dependency graph.
        
        Args:
            task_id: Task identifier
            dependencies: List of task IDs this task depends on
            metadata: Additional task metadata
        """
        self.tasks[task_id] = metadata or {}
        
        if dependencies:
            for dep in dependencies:
                self.graph[dep].append(task_id)
                self.in_degree[task_id] += 1
        
        # Ensure task exists in graph even if no dependencies
        if task_id not in self.graph:
            self.graph[task_id] = []
        if task_id not in self.in_degree:
            self.in_degree[task_id] = 0
    
    def topological_sort(self) -> List[List[str]]:
        """
        Perform topological sort to determine execution order.
        
        Returns execution layers where tasks in each layer can run in parallel.
        
        Returns:
            List of lists, where each inner list is a layer of parallel tasks
        
        Raises:
            ValueError: If circular dependency detected
        """
        # Create a copy of in_degree for processing
        in_degree_copy = self.in_degree.copy()
        
        # Find all tasks with no dependencies (in-degree = 0)
        queue = deque([
            task for task, degree in in_degree_copy.items() if degree == 0
        ])
        
        execution_layers = []
        processed_count = 0
        
        while queue:
            # Current layer: all tasks with satisfied dependencies
            current_layer = list(queue)
            execution_layers.append(current_layer)
            queue.clear()
            
            # Process each task in current layer
            for task in current_layer:
                processed_count += 1
                
                # Reduce in-degree for dependent tasks
                for dependent in self.graph[task]:
                    in_degree_copy[dependent] -= 1
                    
                    # If all dependencies satisfied, add to queue
                    if in_degree_copy[dependent] == 0:
                        queue.append(dependent)
        
        # Check for circular dependencies
        if processed_count != len(self.tasks):
            raise ValueError(
                f"Circular dependency detected! "
                f"Processed {processed_count} of {len(self.tasks)} tasks"
            )
        
        return execution_layers
    
    def get_execution_order(self) -> List[str]:
        """
        Get flat execution order (single task sequence).
        
        Returns:
            List of task IDs in execution order
        """
        layers = self.topological_sort()
        return [task for layer in layers for task in layer]
    
    def find_critical_path(self) -> Tuple[List[str], int]:
        """
        Find the critical path (longest path) through the dependency graph.
        
        Returns:
            Tuple of (critical path task list, total length)
        """
        layers = self.topological_sort()
        
        # Calculate longest path to each task
        longest_path: Dict[str, int] = {}
        predecessor: Dict[str, Optional[str]] = {}
        
        for layer in layers:
            for task in layer:
                # Find longest incoming path
                max_length = 0
                max_pred = None
                
                # Check all tasks that this one depends on
                for pred_task, dependents in self.graph.items():
                    if task in dependents:
                        pred_length = longest_path.get(pred_task, 0) + 1
                        if pred_length > max_length:
                            max_length = pred_length
                            max_pred = pred_task
                
                longest_path[task] = max_length
                predecessor[task] = max_pred
        
        # Find task with longest path
        if not longest_path:
            return ([], 0)
        
        end_task = max(longest_path, key=longest_path.get)
        path_length = longest_path[end_task]
        
        # Reconstruct path
        path = []
        current = end_task
        while current is not None:
            path.append(current)
            current = predecessor.get(current)
        
        path.reverse()
        
        return (path, path_length)
    
    def get_parallel_tasks(self) -> List[Set[str]]:
        """
        Get sets of tasks that can run in parallel.
        
        Returns:
            List of sets, each containing tasks that can run concurrently
        """
        layers = self.topological_sort()
        return [set(layer) for layer in layers]
    
    def detect_circular_dependencies(self) -> Optional[List[str]]:
        """
        Detect circular dependencies in the graph.
        
        Returns:
            List of tasks involved in circular dependency, or None if no cycle
        """
        try:
            self.topological_sort()
            return None
        except ValueError:
            # Find cycle using DFS
            visited = set()
            rec_stack = set()
            cycle = []
            
            def dfs(task: str) -> bool:
                visited.add(task)
                rec_stack.add(task)
                cycle.append(task)
                
                for dependent in self.graph.get(task, []):
                    if dependent not in visited:
                        if dfs(dependent):
                            return True
                    elif dependent in rec_stack:
                        # Cycle found
                        cycle_start = cycle.index(dependent)
                        return True
                
                rec_stack.remove(task)
                cycle.pop()
                return False
            
            for task in self.tasks:
                if task not in visited:
                    if dfs(task):
                        return cycle
            
            return None
    
    def get_dependencies(self, task_id: str) -> List[str]:
        """
        Get all tasks that a given task depends on.
        
        Args:
            task_id: Task identifier
        
        Returns:
            List of task IDs this task depends on
        """
        dependencies = []
        for task, dependents in self.graph.items():
            if task_id in dependents:
                dependencies.append(task)
        return dependencies
    
    def get_dependents(self, task_id: str) -> List[str]:
        """
        Get all tasks that depend on a given task.
        
        Args:
            task_id: Task identifier
        
        Returns:
            List of task IDs that depend on this task
        """
        return self.graph.get(task_id, [])
    
    def visualize(self) -> str:
        """
        Create a text visualization of the dependency graph.
        
        Returns:
            String representation of the graph
        """
        lines = ["Dependency Graph:", "=" * 50]
        
        layers = self.topological_sort()
        
        for i, layer in enumerate(layers):
            lines.append(f"\nLayer {i + 1} (parallel):")
            for task in layer:
                deps = self.get_dependencies(task)
                deps_str = f" (depends on: {', '.join(deps)})" if deps else ""
                lines.append(f"  - {task}{deps_str}")
        
        critical_path, path_length = self.find_critical_path()
        lines.append(f"\nCritical Path (length {path_length}):")
        lines.append(f"  {' → '.join(critical_path)}")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    print("=== Building Dependency Graph ===\n")
    
    graph = DependencyGraph()
    
    # Add tasks with dependencies
    graph.add_task("task-001", dependencies=[], metadata={"agent": "architect"})
    graph.add_task("task-002", dependencies=["task-001"], metadata={"agent": "backend_developer"})
    graph.add_task("task-003", dependencies=["task-001"], metadata={"agent": "frontend_developer"})
    graph.add_task("task-004", dependencies=["task-002", "task-003"], metadata={"agent": "qa_engineer"})
    graph.add_task("task-005", dependencies=["task-004"], metadata={"agent": "devops"})
    
    # Visualize graph
    print(graph.visualize())
    
    print("\n=== Execution Layers ===\n")
    layers = graph.get_parallel_tasks()
    for i, layer in enumerate(layers):
        print(f"Layer {i + 1}: {', '.join(layer)}")
    
    print("\n=== Test Circular Dependency Detection ===\n")
    
    # Create graph with cycle
    bad_graph = DependencyGraph()
    bad_graph.add_task("A", dependencies=["B"])
    bad_graph.add_task("B", dependencies=["C"])
    bad_graph.add_task("C", dependencies=["A"])
    
    cycle = bad_graph.detect_circular_dependencies()
    if cycle:
        print(f"✗ Circular dependency detected: {' → '.join(cycle)}")
    else:
        print("✓ No circular dependencies")
