# Multi-Agent Software Development Framework

**Production-ready multi-agent system with Antigravity orchestration**

A framework for coordinating specialized AI agents to collaboratively build software through structured communication, sprint-based workflows, and deterministic execution.

## Quick Start

```bash
# 1. Initialize workspace
./scripts/init_workspace.sh

# 2. Create a new sprint from requirements
python scripts/start_sprint.py \
  --requirements "Add user authentication with JWT" \
  --output workspace/sprints/sprint-001

# 3. Execute the sprint
python orchestration/antigravity_orchestrator.py \
  --sprint workspace/sprints/sprint-001

# 4. Review deliverables
ls workspace/sprints/sprint-001/deliverables/
```

## Architecture Overview

### Core Philosophy

**Agents are specialists, not generalists.** Each agent has:
- **Fixed Role**: Single, clear responsibility
- **Bounded Scope**: Explicitly defined capabilities
- **Structured I/O**: Contract-defined inputs and outputs
- **No Direct Communication**: All interaction via YAML/JSON files

**Antigravity orchestrates, doesn't decide.** It handles:
- Context injection from workspace files
- Tool routing based on agent permissions
- State management and transitions
- Output validation against contracts
- Deterministic replay from checkpoints

### Work Hierarchy

```
Sprint (bounded unit of work)
  └─> Tasks (atomic assignments)
       └─> Agent Execution (single owner)
            └─> Structured Output (validated)
```

### Agent Roles

| Agent | Responsibility | Input | Output |
|-------|---------------|-------|---------|
| **Product Manager** | Requirements → sprint plan | User requirements | `sprint.yaml` |
| **Architect** | System design | Sprint goals | `architecture/design.yaml` |
| **UX Designer** | User experience & wireframes | Requirements + research | Wireframes + user flows |
| **UI Designer** | Visual design & mockups | UX specs + brand guidelines | Mockups + design system |
| **Backend Developer** | API/service implementation | Architecture spec | Code + tests |
| **Frontend Developer** | UI/UX implementation | Architecture spec | Code + tests |
| **QA Engineer** | Test creation & validation | Code + requirements | Test suite + report |
| **DevOps** | Deployment & infrastructure | Tested code | Deployment config |
| **Code Reviewer** | Quality & security review | Pull request | Review comments |
| **Documentation** | Maintain docs | Code + architecture | Updated docs |

### Communication Model

```
┌─────────────┐
│   Sprint    │
│   sprint.yaml│
└──────┬──────┘
       │
┌──────▼──────┐     ┌──────────────┐
│   Task 1    │────▶│ Agent Input  │
│ assignment  │     │ (YAML/JSON)  │
└──────┬──────┘     └──────┬───────┘
       │                   │
       │            ┌──────▼───────┐
       │            │ Antigravity  │
       │            │ Orchestrator │
       │            └──────┬───────┘
       │                   │
       │            ┌──────▼───────┐
       │            │ Agent Exec   │
       │            └──────┬───────┘
       │                   │
┌──────▼──────┐     ┌──────▼───────┐
│  Task 2     │◀────│ Agent Output │
│ (dependent) │     │ (validated)  │
└─────────────┘     └──────────────┘
```

**No agent talks directly to another agent.** All outputs are written to workspace files, validated against schemas, then read by subsequent agents.

## Directory Structure

```
ATG-agent/
├── agents/
│   ├── registry.yaml              # Agent definitions
│   └── contracts/                 # JSON Schema contracts
│       ├── product_manager.json
│       ├── architect.json
│       └── ...
├── config/
│   ├── framework.yaml             # Framework settings
│   └── agent_tools.yaml           # Tool permissions
├── orchestration/
│   ├── antigravity_orchestrator.py  # Main orchestrator
│   ├── sprint_manager.py          # Sprint lifecycle
│   ├── task_router.py             # Task assignment
│   ├── dependency_graph.py        # Dependency resolution
│   ├── context_builder.py         # Context injection
│   └── tool_registry.py           # Tool access control
├── validation/
│   ├── contract_validator.py      # Schema validation
│   ├── scope_checker.py           # Scope enforcement
│   └── immutability_guard.py      # Immutability rules
├── schemas/
│   └── communication.yaml         # Communication schemas
├── workspace/
│   ├── _templates/                # YAML templates
│   └── sprints/
│       └── {sprint-id}/
│           ├── sprint.yaml
│           ├── architecture/
│           ├── tasks/
│           │   └── {task-id}/
│           │       ├── assignment.yaml
│           │       ├── inputs/
│           │       ├── outputs/
│           │       └── state.yaml
│           └── deliverables/
├── examples/
│   ├── simple_feature_sprint/     # Full feature example
│   ├── bugfix_workflow/           # Bugfix example
│   └── architecture_review/       # Architecture approval
├── scripts/
│   ├── init_workspace.sh          # Initialize workspace
│   ├── start_sprint.py            # Create new sprint
│   └── execute_task.py            # Run agent on task
├── tests/
│   ├── test_schemas.py
│   ├── test_sprint_manager.py
│   └── ...
└── docs/
    ├── framework_overview.md      # Detailed architecture
    ├── agent_guide.md             # Per-agent documentation
    ├── orchestration_guide.md     # Orchestration details
    └── sprint_playbook.md         # Sprint execution guide
```

## Key Features

### 🔒 Scope Enforcement
Agents reject tasks outside their defined capabilities. No scope creep.

### ✅ Contract Validation
All agent outputs validated against JSON Schema before propagation.

### 🔄 Deterministic Replay
Checkpoint-based replay for debugging and auditing.

### 🛡️ Immutability Guards
Architecture frozen after approval. No retroactive changes.

### 🔧 Tool Sandboxing
Agents access only authorized tools. No merge/deploy from coding agents.

### 📊 Dependency Management
DAG-based task ordering. Parallel execution where possible.

## Usage Examples

### Starting a New Sprint

```python
from orchestration.sprint_manager import SprintManager

manager = SprintManager()
sprint_id = manager.create_sprint(
    requirements="Add OAuth2 authentication",
    sprint_name="auth-sprint-001"
)
```

### Executing a Task

```python
from orchestration.antigravity_orchestrator import AntigravityOrchestrator

orchestrator = AntigravityOrchestrator()
result = orchestrator.execute_agent(
    agent_id="backend_developer",
    task_id="task-003",
    checkpoint_every=5
)
```

### Validating Agent Output

```python
from validation.contract_validator import ContractValidator

validator = ContractValidator()
is_valid = validator.validate(
    agent_id="architect",
    output=agent_output,
    schema_path="agents/contracts/architect.json"
)
```

## Documentation

- **[Framework Overview](docs/framework_overview.md)** - Architecture and design principles
- **[Agent Guide](docs/agent_guide.md)** - Per-agent roles and contracts
- **[Orchestration Guide](docs/orchestration_guide.md)** - How Antigravity works
- **[Sprint Playbook](docs/sprint_playbook.md)** - Running sprints step-by-step

## Examples

Browse `examples/` for complete walkthroughs:
- **[simple_feature_sprint](examples/simple_feature_sprint/)** - Full feature development
- **[bugfix_workflow](examples/bugfix_workflow/)** - Bug fix process
- **[architecture_review](examples/architecture_review/)** - Architecture approval flow

## Testing

```bash
# Run all tests
pytest tests/ -v

# Test specific component
pytest tests/test_contract_validator.py -v

# Run integration tests
python scripts/run_example.py --example simple_feature_sprint --validate
```

## Design Principles

### 1. Separation of Concerns
Agents are tools with specific purposes. Antigravity orchestrates but doesn't make architectural decisions.

### 2. Explicit Over Implicit
All communication is structured, versioned, and schema-validated. No magic, no hidden state.

### 3. Fail Fast
Invalid outputs rejected immediately. Agents must fix before proceeding.

### 4. Idempotency
Operations are repeatable. Replay produces identical results.

### 5. Audit Trail
Every action logged with full context for debugging and compliance.

## Non-Goals

- ❌ No LangChain/AutoGPT-style autonomous loops
- ❌ No agent-to-agent direct communication
- ❌ No shared vector memory or knowledge graphs
- ❌ No single "god agent"
- ❌ No shared mutable global memory

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## License

MIT License - See [LICENSE](LICENSE) for details.

---

**Built for production. Designed for collaboration. Orchestrated by Antigravity.**
