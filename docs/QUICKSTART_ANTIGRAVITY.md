# Quick Start: Running the Framework in Antigravity

## You're Already in Antigravity!

Since you're using Antigravity right now, you can run the framework directly in this environment. Here's how:

---

## Method 1: Direct Execution (Simplest)

### Step 1: Initialize the Workspace

```bash
cd /Users/phamduclinh/ATG-agent
./scripts/init_workspace.sh
```

### Step 2: Create Your First Sprint

```bash
python scripts/start_sprint.py \
  --requirements "Build a simple todo list app with user authentication" \
  --name "Todo App MVP"
```

This creates a sprint structure in `workspace/sprints/sprint-001/`

### Step 3: Ask Antigravity to Execute Agents

Instead of calling the Antigravity API programmatically, you can **ask me (Antigravity) directly** to act as each agent:

**Example conversation:**

```
You: "Act as the Product Manager agent for sprint-001. 
     Read the requirements and create a detailed sprint plan 
     following the product_manager_output.json schema."

Antigravity: [Analyzes requirements, creates sprint plan, 
              saves to workspace/sprints/sprint-001/sprint.yaml]

You: "Act as the Architect agent for task-001. 
     Design the system architecture for the todo app."

Antigravity: [Creates architecture design, 
              saves to workspace/sprints/sprint-001/architecture/design.yaml]

You: "Act as the UX Designer agent for task-002.
     Create user flows and wireframes for the todo app."

Antigravity: [Generates wireframes using generate_image,
              creates user flows, saves specifications]
```

---

## Method 2: Semi-Automated Execution

### Create a Simple Orchestrator Script

```python
# run_sprint_with_antigravity.py
"""
This script helps you run sprints by prompting you to 
ask Antigravity to execute each agent.
"""

import yaml
from pathlib import Path

def run_sprint_interactive(sprint_id):
    """Guide user through sprint execution with Antigravity."""
    
    sprint_dir = Path(f"workspace/sprints/{sprint_id}")
    sprint_file = sprint_dir / "sprint.yaml"
    
    # Load sprint
    with open(sprint_file, 'r') as f:
        sprint = yaml.safe_load(f)
    
    print(f"\n{'='*60}")
    print(f"SPRINT: {sprint['name']}")
    print(f"{'='*60}\n")
    
    print("Requirements:")
    print(sprint.get('requirements', 'Not specified'))
    
    print("\n" + "="*60)
    print("STEP 1: Product Manager Agent")
    print("="*60)
    print("\nCopy and paste this to Antigravity:\n")
    print(f"""
Act as the Product Manager agent for {sprint_id}.

Requirements:
{sprint.get('requirements', '')}

Your task:
1. Analyze the requirements
2. Define sprint goals and success criteria
3. Break down work into tasks
4. Assign each task to the appropriate agent
5. Estimate task complexity (1-10)
6. Define task dependencies

Output the result as a YAML file matching the product_manager_output.json schema.
Save it to workspace/sprints/{sprint_id}/sprint.yaml

After you complete this, I'll ask you to act as the next agent.
""")
    
    input("\nPress Enter after Antigravity completes the PM task...")
    
    # Reload sprint with PM updates
    with open(sprint_file, 'r') as f:
        sprint = yaml.safe_load(f)
    
    tasks = sprint.get('tasks', [])
    
    print("\n" + "="*60)
    print("STEP 2: Execute Tasks in Order")
    print("="*60)
    
    for i, task in enumerate(tasks, 1):
        print(f"\n--- Task {i}/{len(tasks)}: {task['id']} ---")
        print(f"Agent: {task['agent']}")
        print(f"Title: {task.get('title', 'N/A')}")
        
        print("\nCopy and paste this to Antigravity:\n")
        print(f"""
Act as the {task['agent']} agent for {sprint_id}, task {task['id']}.

Task: {task.get('title', '')}
Description: {task.get('description', '')}

Dependencies: {task.get('depends_on', [])}

Follow your agent contract and save outputs to:
workspace/sprints/{sprint_id}/tasks/{task['id']}/outputs/

After completion, update the task state to 'completed'.
""")
        
        input(f"\nPress Enter after Antigravity completes {task['id']}...")
    
    print("\n" + "="*60)
    print("✓ SPRINT COMPLETE!")
    print("="*60)
    print(f"\nReview deliverables in: {sprint_dir}/deliverables/")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python run_sprint_with_antigravity.py <sprint-id>")
        sys.exit(1)
    
    sprint_id = sys.argv[1]
    run_sprint_interactive(sprint_id)
```

### Usage:

```bash
# Create sprint first
python scripts/start_sprint.py \
  --requirements "Your requirements here" \
  --name "Sprint Name"

# Run the interactive guide
python run_sprint_with_antigravity.py sprint-001
```

This script will guide you through asking Antigravity to execute each agent in order.

---

## Method 3: Fully Automated (Advanced)

For this, you'd need to set up the Antigravity API integration as described in the integration guide. But since you're already in an Antigravity session, Method 1 or 2 is simpler.

---

## Example: Let's Run a Real Sprint Right Now!

### I can execute this for you immediately:

**Step 1: Create a sprint**

Tell me:
1. What do you want to build?
2. What's the sprint name?

**Step 2: I'll act as each agent**

I'll execute each agent role sequentially:
- Product Manager → Create sprint plan
- Architect → Design architecture
- UX Designer → Create wireframes
- UI Designer → Create mockups
- Backend Developer → Write code
- Frontend Developer → Write UI code
- QA Engineer → Write tests
- DevOps → Create deployment config
- Documentation → Update docs

**Step 3: You review and approve**

At key points (like architecture approval), I'll ask for your review.

---

## Quick Demo Sprint

Want to see it in action? Just say:

**"Create a sprint for building a simple blog platform with posts and comments"**

And I'll:
1. Create the sprint structure
2. Act as Product Manager to create the plan
3. Act as Architect to design the system
4. Continue through all agents
5. Deliver a complete, working implementation

---

## Key Advantages of Running in Antigravity

✅ **No API setup needed** - You're already here!
✅ **Interactive** - You can guide and approve at each step
✅ **Full tool access** - I can use all tools (generate_image, write_to_file, etc.)
✅ **Immediate execution** - No waiting for API calls
✅ **Iterative** - You can ask me to revise any agent's output

---

## What Would You Like to Build?

Tell me what you want to create, and I'll run the entire framework for you right now, acting as each agent in sequence! 🚀

**Example prompts:**
- "Build a user authentication system"
- "Create a task management app"
- "Design and implement a landing page for a SaaS product"
- "Build a REST API for a blog platform"

Just tell me what you want, and I'll orchestrate all the agents to build it!
