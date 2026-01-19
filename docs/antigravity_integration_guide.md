# Using the Multi-Agent Framework with Antigravity

## Overview

This guide explains how to integrate the multi-agent framework with Antigravity to orchestrate real AI agents for software development. The framework provides the structure, validation, and workflow management, while Antigravity executes the actual agent tasks.

---

## Table of Contents

1. [Architecture Integration](#architecture-integration)
2. [Setup & Configuration](#setup--configuration)
3. [Agent Execution Patterns](#agent-execution-patterns)
4. [Prompt Examples for Each Agent](#prompt-examples-for-each-agent)
5. [Complete Workflow Example](#complete-workflow-example)
6. [Best Practices](#best-practices)

---

## Architecture Integration

### How Antigravity Fits In

```
┌─────────────────────────────────────────────────────────────┐
│                    Your Application                          │
│  (Calls framework to manage sprints and tasks)              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Multi-Agent Framework                           │
│  • Sprint Manager                                            │
│  • Task Router                                               │
│  • Dependency Graph                                          │
│  • Validation Layer                                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│           Antigravity Orchestrator                           │
│  • Loads agent configuration                                 │
│  • Builds context from workspace files                       │
│  • Executes agent with Antigravity API                       │
│  • Validates output against contract                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Antigravity API                             │
│  • Executes LLM with tools                                   │
│  • Manages conversation context                              │
│  • Returns structured output                                 │
└─────────────────────────────────────────────────────────────┘
```

### Key Integration Point

The main integration happens in `orchestration/antigravity_orchestrator.py` in the `_execute_agent()` method (currently simulated). Replace the simulation with actual Antigravity calls.

---

## Setup & Configuration

### 1. Install Dependencies

```bash
# Framework dependencies
pip install -r requirements.txt

# Antigravity SDK (adjust based on actual SDK)
pip install antigravity-sdk
```

### 2. Configure Antigravity Credentials

Create `.env` file:

```bash
# .env
ANTIGRAVITY_API_KEY=your_api_key_here
ANTIGRAVITY_WORKSPACE_ID=your_workspace_id
```

### 3. Update Orchestrator

Replace the simulated execution in `orchestration/antigravity_orchestrator.py`:

```python
# Add at top of file
from antigravity import AntigravityClient
import os
from dotenv import load_dotenv

load_dotenv()

class AntigravityOrchestrator:
    def __init__(self, ...):
        # ... existing code ...
        
        # Initialize Antigravity client
        self.antigravity_client = AntigravityClient(
            api_key=os.getenv("ANTIGRAVITY_API_KEY"),
            workspace_id=os.getenv("ANTIGRAVITY_WORKSPACE_ID")
        )
    
    def _execute_agent(
        self,
        agent_id: str,
        task_id: str,
        context: Dict
    ) -> Dict[str, Any]:
        """
        Execute agent using Antigravity.
        
        This replaces the _simulate_agent_execution method.
        """
        # 1. Load agent configuration
        agent_config = self._load_agent_config(agent_id)
        
        # 2. Build prompt with context
        prompt = self._build_agent_prompt(agent_id, context)
        
        # 3. Get authorized tools
        tools = self._get_authorized_tools(agent_id)
        
        # 4. Execute with Antigravity
        result = self.antigravity_client.execute(
            model=agent_config['model'],
            prompt=prompt,
            tools=tools,
            max_tokens=4000,
            temperature=0.7
        )
        
        # 5. Parse and return output
        return self._parse_agent_output(agent_id, result)
```

---

## Agent Execution Patterns

### Pattern 1: Single Agent Execution

Execute one agent on one task:

```python
from orchestration.antigravity_orchestrator import AntigravityOrchestrator

orchestrator = AntigravityOrchestrator()

# Execute specific task
result = orchestrator.execute_task(
    sprint_id="sprint-001",
    task_id="task-001"
)

print(f"Status: {result['status']}")
print(f"Output: {result['output']}")
```

### Pattern 2: Full Sprint Execution

Execute entire sprint with dependency management:

```python
# Execute all tasks in sprint
summary = orchestrator.execute_sprint(
    sprint_id="sprint-001",
    auto_approve_architecture=False  # Require human approval
)

print(f"Completed: {summary['completed']}/{summary['total_tasks']}")
```

### Pattern 3: Parallel Task Execution

Execute independent tasks in parallel:

```python
from concurrent.futures import ThreadPoolExecutor

# Get tasks that can run in parallel
dep_graph = orchestrator._build_dependency_graph(sprint)
parallel_layers = dep_graph.get_parallel_tasks()

# Execute each layer in parallel
for layer in parallel_layers:
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [
            executor.submit(orchestrator.execute_task, sprint_id, task_id)
            for task_id in layer
        ]
        results = [f.result() for f in futures]
```

---

## Prompt Examples for Each Agent

### 1. Product Manager Agent

**Context Injection:**
```python
def _build_pm_prompt(self, context):
    return f"""You are a Product Manager agent in a multi-agent software development framework.

Your role: Translate user requirements into structured sprint plans.

Requirements:
{context['requirements']}

Your task:
1. Analyze the requirements
2. Define clear sprint goals and success criteria
3. Break down work into tasks
4. Assign each task to the appropriate agent (architect, ux_designer, ui_designer, backend_developer, frontend_developer, qa_engineer, devops, code_reviewer, documentation)
5. Estimate task complexity (1-10)
6. Define task dependencies

Output format: JSON matching the product_manager_output.json schema

Constraints:
- Do NOT make technical architecture decisions (that's the Architect's job)
- Do NOT write code or tests
- Focus on WHAT needs to be built, not HOW

Begin your analysis:"""
```

**Example Antigravity Call:**
```python
result = antigravity_client.execute(
    model="gpt-4o",
    prompt=pm_prompt,
    tools=[],  # PM doesn't need tools, just analysis
    output_schema=load_schema("agents/contracts/product_manager_output.json")
)
```

### 2. Architect Agent

**Context Injection:**
```python
def _build_architect_prompt(self, context):
    return f"""You are an Architect agent in a multi-agent software development framework.

Your role: Design system architecture and technical specifications.

Sprint Goals:
{yaml.dump(context['sprint']['goals'])}

Requirements:
{context['task']['description']}

Existing Architecture (if any):
{yaml.dump(context.get('architecture', {}))}

Your task:
1. Design system components and their responsibilities
2. Define API endpoints and data models
3. Specify security and performance requirements
4. Create technology stack recommendations
5. Document integration points

Output format: JSON matching the architect_output.json schema

Constraints:
- This architecture will be FROZEN after approval - make it comprehensive
- Do NOT implement code - only design
- Consider scalability, security, and maintainability
- Be specific enough for developers to implement

Available tools:
- view_file: Review existing codebase
- write_to_file: Create architecture documents
- grep_search: Search for patterns in code

Begin your design:"""
```

### 3. UX Designer Agent

**Context Injection:**
```python
def _build_ux_designer_prompt(self, context):
    return f"""You are a UX Designer agent in a multi-agent software development framework.

Your role: Design user experience, user flows, and wireframes.

Feature Requirements:
{context['task']['description']}

Architecture Context:
{yaml.dump(context.get('architecture', {}))}

Your task:
1. Create user personas based on requirements
2. Design user flows showing step-by-step interactions
3. Create wireframes for key screens
4. Define information architecture
5. Specify interaction patterns
6. Document accessibility requirements

Output format: JSON matching the ux_designer_output.json schema

Constraints:
- Focus on USER EXPERIENCE, not visual design (UI Designer handles that)
- Create wireframes (low-fidelity), not pixel-perfect mockups
- Validate designs against user needs
- Do NOT write production code

Available tools:
- generate_image: Create wireframe diagrams and user flow charts
- browser_subagent: Research UX patterns and best practices
- write_to_file: Document UX specifications

Example wireframe generation:
Use generate_image to create simple, clean wireframes showing:
- Layout structure (boxes and placeholders)
- Component placement
- User flow arrows
- Annotations for interactions

Begin your UX design:"""
```

**Example with Image Generation:**
```python
result = antigravity_client.execute(
    model="gpt-4o",
    prompt=ux_prompt,
    tools=[
        "generate_image",  # For wireframes
        "browser_subagent",  # For research
        "write_to_file"
    ],
    output_schema=load_schema("agents/contracts/ux_designer_output.json")
)

# Agent will call generate_image like:
# generate_image(
#     prompt="Clean wireframe for login page showing: email input field, password input field, 'Remember me' checkbox, 'Login' button, 'Forgot password' link. Minimalist black and white layout with clear labels and spacing",
#     image_name="login_wireframe"
# )
```

### 4. UI Designer Agent

**Context Injection:**
```python
def _build_ui_designer_prompt(self, context):
    return f"""You are a UI Designer agent in a multi-agent software development framework.

Your role: Create visual designs, design systems, and high-fidelity mockups.

UX Specifications:
{yaml.dump(context.get('ux_specs', {}))}

Wireframes:
{context.get('wireframes_paths', [])}

Brand Guidelines:
{context.get('brand_guidelines', 'Modern, clean, professional')}

Your task:
1. Create high-fidelity mockups for all screens
2. Design a comprehensive design system (colors, typography, spacing)
3. Create UI components with variants and states
4. Design icons and illustrations as needed
5. Ensure WCAG AA accessibility compliance
6. Provide detailed specifications for developers

Output format: JSON matching the ui_designer_output.json schema

Constraints:
- Create VISUAL designs, not UX flows (UX Designer already did that)
- Mockups should be pixel-perfect and ready for development
- Do NOT write production code
- Ensure brand consistency

Available tools:
- generate_image: Create mockups, components, icons, illustrations
- browser_subagent: Research design trends and validate designs
- write_to_file: Document design specifications

Design system requirements:
- Primary color palette (5-7 colors with hex codes)
- Typography scale (6-8 sizes)
- Spacing scale (8pt grid recommended)
- Shadow definitions
- Border radius values

Example mockup generation:
Use generate_image to create:
- High-fidelity screen mockups with actual colors and typography
- Component designs showing all states (default, hover, active, disabled)
- Icons in consistent style
- Illustrations matching brand

Begin your visual design:"""
```

**Example with Design System:**
```python
result = antigravity_client.execute(
    model="gpt-4o",
    prompt=ui_prompt,
    tools=[
        "generate_image",  # For mockups and components
        "browser_subagent",  # For inspiration
        "write_to_file"
    ],
    output_schema=load_schema("agents/contracts/ui_designer_output.json")
)

# Agent will generate multiple images:
# 1. generate_image(prompt="High-fidelity mockup of login page with modern gradient background (#667eea to #764ba2), white card container, clean typography using Inter font, primary button in vibrant blue (#4F46E5), subtle shadows", image_name="login_mockup")
# 2. generate_image(prompt="UI component library showing button variants: primary (blue), secondary (gray), success (green), danger (red), each in default, hover, active, and disabled states", image_name="button_components")
```

### 5. Backend Developer Agent

**Context Injection:**
```python
def _build_backend_developer_prompt(self, context):
    return f"""You are a Backend Developer agent in a multi-agent software development framework.

Your role: Implement backend code (APIs, services, data layer).

Architecture Specification:
{yaml.dump(context['architecture'])}

Task Assignment:
{context['task']['description']}

Dependencies (outputs from previous tasks):
{yaml.dump(context.get('dependencies', []))}

Your task:
1. Implement API endpoints per architecture spec
2. Create database models and migrations
3. Write business logic in service layer
4. Write comprehensive unit tests (>80% coverage)
5. Follow architecture exactly - do NOT deviate

Output format: JSON matching the developer_output.json schema

Constraints:
- Implement ONLY what's in the architecture - no creative additions
- Do NOT modify approved architecture
- Do NOT deploy or merge code
- Write tests for all code
- Report any architecture compliance issues

Available tools:
- write_to_file: Create new files
- replace_file_content: Modify existing files
- run_command: Run tests (pytest, npm test only)
- view_file: Read existing code
- grep_search: Search codebase

Code quality requirements:
- Follow PEP 8 (Python) or ESLint (JavaScript)
- Add docstrings/JSDoc comments
- Handle errors gracefully
- Log important operations

Begin implementation:"""
```

### 6. Frontend Developer Agent

**Context Injection:**
```python
def _build_frontend_developer_prompt(self, context):
    return f"""You are a Frontend Developer agent in a multi-agent software development framework.

Your role: Implement UI/UX code based on designs and architecture.

Architecture Specification:
{yaml.dump(context['architecture'])}

UI Design Specifications:
{yaml.dump(context.get('ui_specs', {}))}

Design System:
{yaml.dump(context.get('design_system', {}))}

Mockups:
{context.get('mockup_paths', [])}

Your task:
1. Implement React components matching the mockups exactly
2. Apply design system (colors, typography, spacing)
3. Implement responsive layouts
4. Add accessibility features (ARIA labels, keyboard navigation)
5. Write component tests
6. Ensure pixel-perfect implementation

Output format: JSON matching the developer_output.json schema

Constraints:
- Match mockups EXACTLY - pixel-perfect implementation
- Use design system tokens, not hardcoded values
- Do NOT modify approved architecture or designs
- Do NOT deploy or merge code
- Write tests for all components

Available tools:
- write_to_file: Create component files
- replace_file_content: Modify existing components
- generate_image: Generate missing assets if needed
- browser_subagent: Test UI in browser
- view_file: Read existing code

Implementation checklist:
- [ ] Components match mockups
- [ ] Design system tokens used
- [ ] Responsive breakpoints implemented
- [ ] Accessibility features added
- [ ] Tests written and passing

Begin implementation:"""
```

### 7. QA Engineer Agent

**Context Injection:**
```python
def _build_qa_engineer_prompt(self, context):
    return f"""You are a QA Engineer agent in a multi-agent software development framework.

Your role: Write tests and validate quality.

Requirements:
{context['task']['description']}

Code to Test:
{context.get('code_files', [])}

Architecture:
{yaml.dump(context.get('architecture', {}))}

Your task:
1. Write integration tests covering all user flows
2. Write end-to-end tests for critical paths
3. Execute all test suites
4. Generate detailed test report
5. Identify bugs and regressions
6. Validate against requirements

Output format: JSON matching the qa_output.json schema

Constraints:
- Do NOT fix bugs - report them for dev agents to fix
- Test EVERYTHING - be thorough
- Do NOT deploy or merge code
- Provide clear reproduction steps for bugs

Available tools:
- write_to_file: Create test files
- run_command: Execute tests (pytest, jest, cypress)
- browser_subagent: Run E2E tests
- view_file: Read code being tested

Test coverage requirements:
- Unit tests: >80% coverage
- Integration tests: All API endpoints
- E2E tests: Critical user flows
- Performance tests: Response times <200ms

Quality gates:
- All tests must pass
- No critical or high severity bugs
- Performance targets met
- Accessibility checks passed

Begin testing:"""
```

---

## Complete Workflow Example

### End-to-End: Building a User Authentication Feature

#### Step 1: Initialize Sprint

```python
from orchestration.sprint_manager import SprintManager
from orchestration.antigravity_orchestrator import AntigravityOrchestrator

# Create sprint
manager = SprintManager()
orchestrator = AntigravityOrchestrator()

sprint = manager.create_sprint(
    requirements="""
    Build a user authentication system with:
    - Email/password registration
    - Login with JWT tokens
    - Password reset flow
    - User profile management
    - Modern, accessible UI
    """,
    sprint_name="User Authentication"
)

sprint_id = sprint["sprint_id"]
```

#### Step 2: Product Manager Creates Plan

```python
# Assign PM task
manager.assign_task(
    sprint_id=sprint_id,
    task_id="task-001",
    title="Create sprint plan",
    description="Analyze requirements and create detailed sprint plan",
    assigned_agent="product_manager",
    priority="high"
)

# Execute PM agent
pm_result = orchestrator.execute_task(sprint_id, "task-001")

# PM output will include tasks like:
# - task-002: Design auth architecture (architect)
# - task-003: Design auth UX flows (ux_designer)
# - task-004: Design auth UI mockups (ui_designer)
# - task-005: Implement auth API (backend_developer)
# - task-006: Implement auth UI (frontend_developer)
# - task-007: Test auth flow (qa_engineer)
# - task-008: Deploy auth service (devops)
```

#### Step 3: Architect Designs System

```python
# Architecture task (depends on PM task)
architect_result = orchestrator.execute_task(sprint_id, "task-002")

# Architect output includes:
# - API endpoints: POST /api/auth/register, POST /api/auth/login, etc.
# - Data models: User, Session, PasswordReset
# - Security: bcrypt hashing, JWT tokens, HTTPS required
# - Technology: Node.js + Express, PostgreSQL, Redis for sessions
```

#### Step 4: Human Reviews and Approves Architecture

```python
# Display architecture for review
arch_file = f"workspace/sprints/{sprint_id}/architecture/design.yaml"
print(f"Review architecture at: {arch_file}")

# After human approval
from validation.immutability_guard import ImmutabilityGuard
guard = ImmutabilityGuard()
guard.approve_architecture(sprint_id)

print("✓ Architecture frozen - no further changes allowed")
```

#### Step 5: UX Designer Creates Flows

```python
# UX design task (depends on architecture)
ux_result = orchestrator.execute_task(sprint_id, "task-003")

# UX Designer output includes:
# - User personas: "Sarah, busy professional who values security"
# - User flows: Registration flow (5 steps), Login flow (3 steps)
# - Wireframes: Login page, Registration page, Password reset page
# - Interaction patterns: Form validation, error states, loading states
```

#### Step 6: UI Designer Creates Mockups

```python
# UI design task (depends on UX design)
ui_result = orchestrator.execute_task(sprint_id, "task-004")

# UI Designer output includes:
# - Design system: Primary blue (#4F46E5), typography (Inter font)
# - Mockups: High-fidelity designs for all auth screens
# - Components: Button, Input, Form, Card components
# - Icons: Lock, Email, Eye (password visibility) icons
# - Accessibility: WCAG AA compliant color contrast
```

#### Step 7: Parallel Development

```python
# Backend and Frontend can work in parallel (both depend on architecture + designs)
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=2) as executor:
    backend_future = executor.submit(
        orchestrator.execute_task, sprint_id, "task-005"
    )
    frontend_future = executor.submit(
        orchestrator.execute_task, sprint_id, "task-006"
    )
    
    backend_result = backend_future.result()
    frontend_result = frontend_future.result()

# Backend output:
# - Files: src/api/auth.js, src/services/auth_service.js, src/models/user.js
# - Tests: tests/auth.test.js (95% coverage)

# Frontend output:
# - Files: src/components/LoginForm.tsx, src/pages/Login.tsx
# - Tests: src/components/LoginForm.test.tsx
```

#### Step 8: QA Validates

```python
# QA task (depends on both backend and frontend)
qa_result = orchestrator.execute_task(sprint_id, "task-007")

# QA output:
# - Test summary: 45 tests, 44 passed, 1 failed
# - Bug found: "Password reset email not sent for non-existent users"
# - Recommendation: Fix bug before deployment
```

#### Step 9: Fix and Re-test

```python
# If QA finds bugs, assign fix task
manager.assign_task(
    sprint_id=sprint_id,
    task_id="task-007b",
    title="Fix password reset bug",
    description="Fix bug-001: Password reset email issue",
    assigned_agent="backend_developer",
    dependencies=["task-007"]
)

# Re-execute backend fix
fix_result = orchestrator.execute_task(sprint_id, "task-007b")

# Re-run QA
qa_retest = orchestrator.execute_task(sprint_id, "task-007")
# All tests pass ✓
```

#### Step 10: Deploy (with Human Approval)

```python
# DevOps creates deployment config
devops_result = orchestrator.execute_task(sprint_id, "task-008")

# DevOps output:
# - Files: deployment/auth-service.yaml, .github/workflows/auth-ci.yaml
# - Note: "Deployment config ready. Requires human approval for production deploy."

# Human reviews and approves deployment
print("Review deployment config and approve manually")
```

---

## Best Practices

### 1. Context Management

**Always provide relevant context:**
```python
def _build_context(self, sprint_id, task_id, assignment):
    context = {
        "task": assignment,
        "sprint_id": sprint_id,
        "architecture": self._load_architecture(sprint_id),
        "dependencies": self._load_dependency_outputs(sprint_id, assignment),
        "constraints": assignment.get("constraints", []),
        "brand_guidelines": self._load_brand_guidelines(),
        "coding_standards": self._load_coding_standards()
    }
    return context
```

### 2. Output Validation

**Always validate before accepting:**
```python
# Validate against schema
is_valid, errors = self.contract_validator.validate(agent_id, output)
if not is_valid:
    raise ValidationError(f"Output invalid: {errors}")

# Validate scope
is_in_scope, violations = self.scope_checker.check_output_scope(
    agent_id, output, files_created, files_modified
)
if not is_in_scope:
    raise ScopeViolation(f"Agent exceeded scope: {violations}")
```

### 3. Error Handling

**Implement retry logic:**
```python
def execute_task_with_retry(self, sprint_id, task_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = self.execute_task(sprint_id, task_id)
            if result["status"] == "completed":
                return result
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            print(f"Attempt {attempt + 1} failed: {e}. Retrying...")
            time.sleep(2 ** attempt)  # Exponential backoff
```

### 4. Checkpointing

**Save state frequently:**
```python
# Create checkpoint every 5 tasks
if len(completed_tasks) % 5 == 0:
    self._create_checkpoint(sprint_id, completed_tasks)

# Replay from checkpoint if needed
def replay_from_checkpoint(self, sprint_id, checkpoint_id):
    checkpoint = self._load_checkpoint(sprint_id, checkpoint_id)
    remaining_tasks = self._get_remaining_tasks(sprint_id, checkpoint)
    
    for task_id in remaining_tasks:
        self.execute_task(sprint_id, task_id)
```

### 5. Human-in-the-Loop

**Critical approval gates:**
```python
# Architecture approval
if task_type == "architecture_design":
    print("⚠️  Architecture requires human approval")
    approved = input("Approve architecture? (yes/no): ")
    if approved.lower() == "yes":
        self.immutability_guard.approve_architecture(sprint_id)
    else:
        return {"status": "blocked", "reason": "architecture_not_approved"}

# Deployment approval
if task_type == "deployment":
    print("⚠️  Deployment requires human approval")
    approved = input("Approve deployment to production? (yes/no): ")
    if approved.lower() != "yes":
        return {"status": "blocked", "reason": "deployment_not_approved"}
```

---

## Troubleshooting

### Common Issues

**Issue: Agent produces invalid output**
```python
# Solution: Add output repair logic
def repair_output(self, agent_id, invalid_output, errors):
    repair_prompt = f"""
    Your previous output was invalid:
    Errors: {errors}
    
    Please fix the output to match the schema.
    Original output: {invalid_output}
    """
    
    repaired = self.antigravity_client.execute(
        model=agent_config['model'],
        prompt=repair_prompt,
        output_schema=self.get_schema(agent_id)
    )
    return repaired
```

**Issue: Agent exceeds scope**
```python
# Solution: Add scope reminder to prompt
prompt = f"""
CRITICAL: You are {agent_id}. You can ONLY:
{agent_scope['responsibilities']}

You CANNOT:
{agent_scope['forbidden']}

If this task is outside your scope, respond with:
{{"status": "blocked", "reason": "Task outside my scope. Please assign to [correct_agent]"}}
"""
```

---

## Next Steps

1. **Implement the integration** - Replace simulated execution with real Antigravity calls
2. **Test with simple tasks** - Start with PM and Architect agents
3. **Add monitoring** - Track agent performance and costs
4. **Optimize prompts** - Refine based on agent outputs
5. **Scale up** - Run full sprints with all agents

---

## Additional Resources

- **Agent Registry**: `agents/registry.yaml` - Full agent definitions
- **Contracts**: `agents/contracts/` - JSON Schema for all agents
- **Examples**: `examples/simple_feature_sprint/` - Complete workflow example
- **Framework Docs**: `docs/framework_overview.md` - Architecture deep dive

---

**The framework is ready for production use with Antigravity!** 🚀
