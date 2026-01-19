#!/usr/bin/env python3
"""
Start Sprint CLI

Command-line tool to create and initialize a new sprint.

Usage:
  python scripts/start_sprint.py --requirements "Add user auth" --name "Auth Sprint"
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestration.sprint_manager import SprintManager


def main():
    parser = argparse.ArgumentParser(
        description="Create and initialize a new sprint"
    )
    parser.add_argument(
        "--requirements",
        required=True,
        help="Sprint requirements (natural language)"
    )
    parser.add_argument(
        "--name",
        required=True,
        help="Human-readable sprint name"
    )
    parser.add_argument(
        "--sprint-id",
        help="Optional sprint ID (auto-generated if not provided)"
    )
    parser.add_argument(
        "--workspace",
        default="workspace/sprints",
        help="Workspace root directory"
    )
    
    args = parser.parse_args()
    
    # Initialize sprint manager
    manager = SprintManager(workspace_root=args.workspace)
    
    # Create sprint
    print(f"\nCreating sprint: {args.name}")
    print(f"Requirements: {args.requirements}\n")
    
    sprint = manager.create_sprint(
        requirements=args.requirements,
        sprint_name=args.name,
        sprint_id=args.sprint_id
    )
    
    sprint_dir = Path(args.workspace) / sprint["sprint_id"]
    
    print(f"\n{'='*60}")
    print("SPRINT CREATED SUCCESSFULLY")
    print(f"{'='*60}")
    print(f"Sprint ID: {sprint['sprint_id']}")
    print(f"Name: {sprint['name']}")
    print(f"Directory: {sprint_dir}")
    print(f"\nNext steps:")
    print(f"1. Product Manager agent should process requirements")
    print(f"2. Review and approve sprint plan")
    print(f"3. Execute: python orchestration/antigravity_orchestrator.py")
    print()


if __name__ == "__main__":
    main()
