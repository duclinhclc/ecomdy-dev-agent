# Framework Overview

## Introduction

The **Multi-Agent Software Development Framework** enables multiple AI agents to collaborate like a real software team through structured communication and deterministic orchestration.

**Core Insight**: Traditional autonomous agent systems fail due to:
- Unclear responsibilities → scope creep
- Direct agent communication → hallucination loops
- Shared mutable state → race conditions
- No replay capability → difficult debugging

This framework solves these issues through:
- **Fixed agent roles** with immutable scopes
- **File-based communication** with schema validation
- **Sprint-based workflow** with dependency management
- **Antigravity orchestration** for deterministic execution

## System Philosophy

### Agents Are Specialists, Not Generalists

Each agent has:
- **Single Responsibility**: One clear role (e.g., "Backend Developer")
- **Bounded Scope**: Explicit list of what they can/cannot do
- **Input Contract**: Exactly what they expect to receive
- **Output Contract**: Exactly what they produce
- **Tool Permissions**: Which tools they can access

**Anti-pattern**: A single agent that "does everything" leads to inconsistent behavior and unpredictable outputs.

**Pattern**: Specialized agents with clear contracts produce reliable, composable outputs.

### Communication Through Structure, Not Dialog

Agents **never** talk directly to each other. Instead:
1. Agent A writes structured output to workspace file
2. Antigravity validates output against Agent A's contract
3. Antigravity routes validated output to Agent B's input
4. Agent B reads structured input, processes, outputs

```mermaid
graph LR
    A[Architect Agent] -->|writes| F1[architecture/design.yaml]
    F1 -->|validated by| V[Antigravity Validator]
    V -->|injects context| B[Backend Dev Agent]
    B -->|writes| F2[src/api/auth.py]
    F2 -->|validated by| V2[Antigravity Validator]
    V2 -->|injects context| Q[QA Agent]
```

**Benefits**:
- No hallucination loops (agents can't confuse each other)
- Full audit trail (every communication logged)
- Deterministic replay (files are immutable snapshots)
- Schema enforcement (invalid outputs rejected early)

### Work Flows Sprint → Task → Agent

All work organized hierarchically:

**Sprint** = Bounded unit of work with a clear goal
- Created by Product Manager Agent
- Contains architecture (frozen after approval)
- Decomposed into tasks
- Produces deliverables

**Task** = Atomic assignment owned by ONE agent
- Has clear inputs and expected outputs
- Depends on zero or more other tasks
- Transitions through states (pending → in-progress → completed)
- Cannot be split or reassigned mid-execution

**Agent Execution** = Single agent processes one task
- Reads inputs from workspace
- Executes within scope and tool permissions
- Writes outputs to workspace
- Transitions task state on completion

```
Sprint: "Add User Authentication"
├─ Task 1: Design auth architecture [Architect]
│  └─ Output: architecture/auth_design.yaml
├─ Task 2: Implement auth API [Backend Dev]
│  ├─ Input: architecture/auth_design.yaml
│  └─ Output: src/api/auth.py, tests/test_auth.py
├─ Task 3: Implement login UI [Frontend Dev]
│  ├─ Input: architecture/auth_design.yaml
│  └─ Output: src/components/Login.tsx
├─ Task 4: Validate auth flow [QA Agent]
│  ├─ Input: All task outputs above
│  └─ Output: qa/auth_test_report.yaml
└─ Task 5: Deploy auth service [DevOps]
   ├─ Input: QA approval
   └─ Output: deployment/auth_config.yaml
```

### Antigravity: Orchestrator, Not Decision-Maker

Antigravity's role is **deterministic coordination**, not autonomous decision-making.

**What Antigravity Does**:
- ✅ Read workspace files and build agent context
- ✅ Route tasks to appropriate agents based on type
- ✅ Inject context (dependencies, prior outputs) into agent prompts
- ✅ Provide agents access to authorized tools only
- ✅ Validate agent outputs against contracts
- ✅ Transition task states based on validation results
- ✅ Checkpoint state for replay
- ✅ Detect and prevent scope violations

**What Antigravity Does NOT Do**:
- ❌ Make architectural decisions (Architect Agent's job)
- ❌ Write code (Developer Agents' job)
- ❌ Decide what to build (Product Manager Agent's job)
- ❌ Modify agent scopes dynamically
- ❌ Override validation failures
- ❌ Merge or deploy code (DevOps Agent's job, requires human approval)

**Analogy**: Antigravity is like a **project coordinator** on a software team:
- Routes tickets to the right team member
- Ensures dependencies are met before assignment
- Validates work against acceptance criteria
- Tracks progress and state
- **Does NOT** do the actual work

## Agent Taxonomy

### 1. Product Manager Agent

**Responsibility**: Translate user requirements into structured sprint plans.

**Scope**:
- ✅ Parse natural language requirements
- ✅ Define sprint goals and success criteria
- ✅ Identify required agent roles
- ✅ Create initial task breakdown
- ❌ Make technical architecture decisions
- ❌ Write code or tests
- ❌ Deploy or merge

**Input**: User requirements (text, documents, feature requests)

**Output**: `sprint.yaml` containing:
- Sprint ID and name
- Goals and success criteria
- High-level task list
- Recommended agent assignments

**Example Output**:
```yaml
sprint_id: sprint-001
name: "User Authentication"
goals:
  - Enable users to sign up with email/password
  - Implement JWT-based session management
  - Add password reset flow
success_criteria:
  - All auth endpoints return 200 for valid inputs
  - UI displays login/signup forms correctly
  - Password reset email sent within 5 seconds
tasks:
  - id: task-001
    title: "Design authentication architecture"
    agent: architect
  - id: task-002
    title: "Implement auth API"
    agent: backend_developer
    depends_on: [task-001]
```

### 2. Architect Agent

**Responsibility**: Design system architecture and technical specifications.

**Scope**:
- ✅ Design system architecture (components, APIs, data models)
- ✅ Define technical constraints and patterns
- ✅ Specify interfaces and contracts
- ✅ Create security and performance guidelines
- ❌ Implement code
- ❌ Write tests
- ❌ Deploy infrastructure

**Input**: Sprint goals, existing architecture documentation

**Output**: `architecture/design.yaml` containing:
- Component breakdown
- API specifications
- Data models
- Security requirements
- Integration points

**Immutability**: Architecture is **frozen after human approval**. No agent (including Architect) can modify it during sprint execution.

**Example Output**:
```yaml
components:
  - name: AuthService
    type: backend
    responsibilities:
      - User registration
      - Login/logout
      - JWT token generation
    endpoints:
      - POST /api/auth/register
      - POST /api/auth/login
      - POST /api/auth/logout
data_models:
  User:
    fields:
      - email: string (unique, indexed)
      - password_hash: string
      - created_at: timestamp
security:
  - Use bcrypt for password hashing
  - JWT expiry: 24 hours
  - Require HTTPS for all auth endpoints
```

### 3. Backend Developer Agent

**Responsibility**: Implement backend code (APIs, services, data layer).

**Scope**:
- ✅ Write backend code per architecture specs
- ✅ Implement API endpoints
- ✅ Create database migrations
- ✅ Write unit tests for backend code
- ❌ Modify approved architecture
- ❌ Deploy or merge code
- ❌ Write frontend code

**Input**: Architecture spec, task assignment

**Output**: 
- Source code files
- Unit tests
- `outputs/implementation_summary.yaml`

**Tool Permissions**:
- ✅ `write_to_file`, `replace_file_content`
- ✅ `run_command` (limited to test execution only)
- ❌ `run_command` (deploy, merge, git push)

### 4. Frontend Developer Agent

**Responsibility**: Implement UI/UX code.

**Scope**:
- ✅ Write frontend code per architecture specs
- ✅ Implement components and pages
- ✅ Style with CSS/frameworks
- ✅ Write frontend unit tests
- ❌ Modify approved architecture
- ❌ Deploy or merge code
- ❌ Write backend code

**Input**: Architecture spec, UI mockups (if provided)

**Output**:
- Frontend source code
- Components and pages
- Tests
- `outputs/implementation_summary.yaml`

**Tool Permissions**:
- ✅ `write_to_file`, `replace_file_content`
- ✅ `generate_image` (for assets)
- ✅ `browser_subagent` (for UI testing)
- ❌ `run_command` (deploy, merge)

### 5. QA Engineer Agent

**Responsibility**: Write tests and validate quality.

**Scope**:
- ✅ Write integration tests
- ✅ Write end-to-end tests
- ✅ Execute test suites
- ✅ Generate test reports
- ✅ Identify bugs and regressions
- ❌ Fix bugs (delegates to appropriate dev agent)
- ❌ Deploy or merge code

**Input**: Code from dev agents, requirements, architecture

**Output**:
- Test files
- `qa/test_report.yaml` (pass/fail, coverage, bugs found)

**Validation Gate**: Sprint cannot proceed to deployment without QA approval.

### 6. DevOps Agent

**Responsibility**: Handle deployment and infrastructure.

**Scope**:
- ✅ Create deployment configurations
- ✅ Set up CI/CD pipelines
- ✅ Configure infrastructure (Docker, K8s, cloud resources)
- ✅ Monitor and logging setup
- ❌ Deploy to production (requires human approval)
- ❌ Modify code or architecture

**Input**: QA-approved code, architecture requirements

**Output**:
- Deployment configs (Dockerfile, k8s manifests, etc.)
- CI/CD configs
- Infrastructure-as-code
- `outputs/deployment_plan.yaml`

**Human Gate**: Actual production deployment requires explicit human approval.

### 7. Code Reviewer Agent

**Responsibility**: Review code for quality, security, and patterns.

**Scope**:
- ✅ Review code against standards
- ✅ Check for security vulnerabilities
- ✅ Validate pattern compliance
- ✅ Provide improvement suggestions
- ❌ Modify code directly
- ❌ Approve architecture changes

**Input**: Code files, architecture spec, coding standards

**Output**: `review/code_review.yaml` with:
- Issues found (security, quality, style)
- Suggestions for improvement
- Approval status

### 8. Documentation Agent

**Responsibility**: Maintain technical documentation.

**Scope**:
- ✅ Generate API documentation
- ✅ Update README files
- ✅ Create architecture diagrams
- ✅ Document deployment procedures
- ❌ Write code or tests
- ❌ Make architectural decisions

**Input**: Code, architecture, sprint summary

**Output**: Updated documentation files (README, API docs, diagrams)

## Communication Protocols

### Workspace Structure

All agent communication happens via files in the `workspace/` directory:

```
workspace/
├── _templates/              # YAML templates for consistency
│   ├── sprint.yaml
│   ├── task_assignment.yaml
│   └── agent_output.yaml
└── sprints/
    └── {sprint-id}/
        ├── sprint.yaml                  # Sprint metadata
        ├── architecture/                # Architect outputs
        │   ├── design.yaml
        │   └── diagrams/
        ├── tasks/                       # Task-specific folders
        │   └── {task-id}/
        │       ├── assignment.yaml      # Task assignment
        │       ├── inputs/              # Context for agent
        │       │   ├── dependencies.yaml
        │       │   └── context.md
        │       ├── outputs/             # Agent outputs
        │       │   ├── summary.yaml
        │       │   └── artifacts/
        │       └── state.yaml           # Task state
        └── deliverables/                # Final sprint outputs
```

### File Formats

All communication files use **YAML or JSON** with strict schemas.

**Sprint Definition** (`sprint.yaml`):
```yaml
sprint_id: string
name: string
goals: [string]
success_criteria: [string]
tasks:
  - id: string
    title: string
    agent: string
    depends_on: [string]
    status: pending|in-progress|completed|failed
created_at: timestamp
architecture_approved: boolean
```

**Task Assignment** (`assignment.yaml`):
```yaml
task_id: string
sprint_id: string
title: string
description: string
assigned_agent: string
dependencies: [string]
inputs:
  - type: file|context
    path: string
expected_outputs:
  - type: code|yaml|report
    description: string
constraints: [string]
```

**Agent Output** (`summary.yaml`):
```yaml
task_id: string
agent_id: string
status: completed|failed|blocked
outputs:
  - path: string
    type: code|config|report
    description: string
issues: [string]  # If failed or blocked
next_steps: [string]
execution_time: number
```

### State Transitions

Tasks move through a defined state machine:

```
pending → in-progress → completed
                     ↓
                   failed → in-progress (retry)
                     ↓
                   blocked (requires human intervention)
```

**Transitions**:
- `pending → in-progress`: Antigravity assigns task to agent
- `in-progress → completed`: Agent output validated successfully
- `in-progress → failed`: Output validation failed
- `failed → in-progress`: Agent retries after fix
- `in-progress → blocked`: Agent cannot proceed (missing deps, unclear requirements)

## Orchestration Model

### Workflow Lifecycle

```mermaid
graph TD
    A[User Requirements] -->|PM Agent| B[sprint.yaml]
    B -->|Architect Agent| C[architecture/design.yaml]
    C -->|Human Review| D{Approved?}
    D -->|No| C
    D -->|Yes| E[Freeze Architecture]
    E -->|Antigravity| F[Build Dependency Graph]
    F -->|Antigravity| G[Assign Tasks]
    G -->|Dev Agents| H[Implement Code]
    H -->|QA Agent| I[Test & Validate]
    I -->|Pass?| J{Passed?}
    J -->|No| H
    J -->|Yes| K[DevOps Agent]
    K -->|Human Approval| L[Deploy]
    K -->|Doc Agent| M[Update Docs]
```

### Context Injection

When executing an agent, Antigravity:

1. **Reads task assignment** (`assignment.yaml`)
2. **Collects dependencies** (outputs from prior tasks)
3. **Loads architecture** (frozen design spec)
4. **Loads templates** (coding standards, patterns)
5. **Builds context prompt**:
   ```
   You are [Agent Role].
   
   Task: [task title and description]
   
   Architecture:
   [relevant architecture sections]
   
   Dependencies:
   [outputs from dependent tasks]
   
   Constraints:
   [scope boundaries and rules]
   
   Expected Output:
   [output contract]
   ```
6. **Executes agent** with context and authorized tools
7. **Validates output** against contract
8. **Persists result** to workspace

### Tool Routing

Agents access tools through Antigravity's tool registry:

```yaml
# config/agent_tools.yaml
backend_developer:
  allowed:
    - write_to_file
    - replace_file_content
    - view_file
    - run_command  # limited to: pytest, npm test
  forbidden:
    - run_command  # git push, docker deploy, etc.

frontend_developer:
  allowed:
    - write_to_file
    - replace_file_content
    - generate_image
    - browser_subagent
  forbidden:
    - run_command

devops:
  allowed:
    - write_to_file
    - run_command  # config validation only
  forbidden:
    - run_command  # no production deploys without human approval
```

When agent requests a tool:
1. Antigravity checks `agent_tools.yaml`
2. If allowed, provides tool access
3. If forbidden, returns error and logs violation

### Validation Pipeline

After agent produces output:

```mermaid
graph LR
    A[Agent Output] --> B{Schema Valid?}
    B -->|No| C[Reject, Return Error]
    B -->|Yes| D{In Scope?}
    D -->|No| E[Reject, Scope Violation]
    D -->|Yes| F{Immutability Check}
    F -->|Violated| G[Reject, Architecture Change]
    F -->|Pass| H[Accept Output]
    H --> I[Transition State]
    I --> J[Persist to Workspace]
```

**Validators**:
- **Contract Validator**: Check output against JSON Schema
- **Scope Checker**: Ensure agent didn't exceed boundaries
- **Immutability Guard**: Prevent architecture changes after approval

### Dependency Resolution

Antigravity builds a **Directed Acyclic Graph (DAG)** of tasks:

```python
# Simplified example
tasks = [
    {"id": "task-001", "depends_on": []},
    {"id": "task-002", "depends_on": ["task-001"]},
    {"id": "task-003", "depends_on": ["task-001"]},
    {"id": "task-004", "depends_on": ["task-002", "task-003"]}
]

# Execution order:
# 1. task-001
# 2. task-002 and task-003 (parallel)
# 3. task-004
```

**Benefits**:
- Maximize parallelization
- Prevent deadlocks
- Clear visualization of sprint progress

### Replay & Debugging

Antigravity creates **checkpoints** during execution:

```
sprint-001/
├── checkpoints/
│   ├── checkpoint-001.json  # After task-001 completed
│   ├── checkpoint-002.json  # After task-002 completed
│   └── checkpoint-003.json  # After task-003 completed
```

To replay from checkpoint:
```bash
python scripts/replay_sprint.py \
  --sprint sprint-001 \
  --from-checkpoint 2
```

This re-executes tasks from checkpoint 2 onward with identical inputs, enabling:
- Bug reproduction
- Testing alternative approaches
- Auditing agent decisions

## Guardrails & Safety

### Scope Enforcement

Agents **must reject** out-of-scope tasks:

```yaml
# task assignment
task_id: task-should-be-rejected
title: "Deploy to production"
assigned_agent: backend_developer

# backend_developer output
status: blocked
issues:
  - "Task 'Deploy to production' is outside my scope."
  - "I can only write code and run tests."
  - "Please assign this to the DevOps agent."
```

If agent attempts out-of-scope work, validation fails.

### Immutability

Once architecture is approved, it's **frozen**:

```yaml
# sprint.yaml
architecture_approved: true
architecture_frozen_at: 2026-01-19T10:00:00Z
```

Any attempt to modify architecture files triggers:
```
ImmutabilityViolation: architecture/design.yaml is frozen.
Cannot modify after approval at 2026-01-19T10:00:00Z.
```

### Single Ownership

Each task owned by **exactly one agent**. No concurrent edits.

```yaml
# tasks/task-002/state.yaml
assigned_to: backend_developer
status: in-progress
locked_at: 2026-01-19T10:05:00Z
locked_by: backend_developer
```

If another agent tries to modify:
```
OwnershipViolation: task-002 is locked by backend_developer.
Cannot modify until task is completed or unlocked.
```

### Human Approval Gates

Critical operations require **explicit human approval**:

- Architecture finalization (Architect → Human)
- Production deployment (DevOps → Human)
- Sprint completion (QA → Human)

These are **not automated** within the framework.

## Scalability

### Parallel Execution

Independent tasks execute concurrently:

```python
# Simplified orchestration
dag = build_dependency_graph(tasks)
layers = topological_sort(dag)

for layer in layers:
    # Execute all tasks in layer in parallel
    results = executor.map(execute_agent, layer)
    validate_all(results)
```

### Agent Pooling

Multiple instances of an agent type for load distribution:

```yaml
# config/framework.yaml
agent_pool:
  backend_developer:
    instances: 3
  frontend_developer:
    instances: 2
```

Antigravity assigns tasks round-robin to available instances.

### Workspace Sharding

Large sprints can partition by component:

```
workspace/sprints/sprint-large/
├── components/
│   ├── auth/
│   │   └── tasks/...
│   ├── payments/
│   │   └── tasks/...
│   └── notifications/
│       └── tasks/...
```

Each component's tasks can run independently.

## Conclusion

This framework provides:
- ✅ **Clear agent responsibilities** via fixed roles and scopes
- ✅ **Structured communication** via YAML/JSON contracts
- ✅ **Organized workflows** via Sprint → Task → Agent hierarchy
- ✅ **Deterministic orchestration** via Antigravity
- ✅ **Safety guarantees** via validation, immutability, and scope enforcement
- ✅ **Scalability** via parallelization and pooling
- ✅ **Debuggability** via replay and audit trails

**Result**: A production-ready system where AI agents collaborate like a real software team.
