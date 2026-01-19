# Simple Feature Sprint Example

This example demonstrates a complete sprint for adding a new feature, from requirements to deployment.

## Sprint Overview

**Goal**: Add user profile management feature

**Participants**:
- Product Manager
- Architect
- Backend Developer
- Frontend Developer
- QA Engineer
- DevOps

## Workflow Steps

### 1. Sprint Creation

Product Manager creates sprint plan from requirements:

```bash
python scripts/start_sprint.py \
  --requirements "Add user profile management with avatar upload and bio editing" \
  --name "User Profiles"
```

**Output**: `workspace/sprints/sprint-001/sprint.yaml`

```yaml
sprint_id: sprint-001
name: User Profiles
goals:
  - Allow users to view and edit their profile
  - Support avatar image uploads
  - Enable bio/description editing
success_criteria:
  - Profile API endpoints functional
  - Profile page displays user data
  - Avatar uploads under 5MB work correctly
tasks:
  - id: task-001
    title: Design profile architecture
    agent: architect
    depends_on: []
  - id: task-002
    title: Implement profile API
    agent: backend_developer
    depends_on: [task-001]
  - id: task-003
    title: Implement profile UI
    agent: frontend_developer
    depends_on: [task-001]
  - id: task-004
    title: Test profile flow
    agent: qa_engineer
    depends_on: [task-002, task-003]
  - id: task-005
    title: Deploy profile service
    agent: devops
    depends_on: [task-004]
```

### 2. Architecture Design

Architect agent designs system (task-001):

**Input**: Sprint goals

**Output**: `architecture/design.yaml`

```yaml
components:
  - name: ProfileService
    type: backend
    responsibilities:
      - Manage user profile data
      - Handle avatar uploads
      - Validate profile updates
    endpoints:
      - method: GET
        path: /api/profile/:userId
        description: Get user profile
      - method: PUT
        path: /api/profile/:userId
        description: Update profile
      - method: POST
        path: /api/profile/:userId/avatar
        description: Upload avatar

data_models:
  Profile:
    fields:
      user_id:
        type: string
        unique: true
        indexed: true
      display_name:
        type: string
        required: true
      bio:
        type: string
        required: false
      avatar_url:
        type: string
        required: false

security:
  - Require authentication for all profile endpoints
  - Validate user can only edit own profile
  - Scan uploaded images for malware
  - Limit avatar size to 5MB
```

**Human Review**: Architecture approved and frozen ✓

### 3. Backend Implementation

Backend Developer implements API (task-002):

**Input**: 
- Architecture design
- Sprint goals

**Output**:
- `src/api/profile.py` - Profile API endpoints
- `src/services/profile_service.py` - Business logic
- `src/models/profile.py` - Data model
- `tests/test_profile_api.py` - Unit tests

**Summary**:
```yaml
files_created:
  - path: src/api/profile.py
    type: source
    lines_of_code: 120
  - path: tests/test_profile_api.py
    type: test
    lines_of_code: 85
tests_written:
  - file: tests/test_profile_api.py
    test_count: 12
    coverage: 94
architecture_compliance:
  compliant: true
  deviations: []
```

### 4. Frontend Implementation

Frontend Developer builds UI (task-003):

**Input**:
- Architecture design
- API specification

**Output**:
- `src/components/ProfileView.tsx` - Profile display component
- `src/components/ProfileEdit.tsx` - Profile editing component
- `src/pages/ProfilePage.tsx` - Profile page
- `tests/ProfileView.test.tsx` - Component tests

**Summary**:
```yaml
files_created:
  - path: src/components/ProfileView.tsx
    type: source
    lines_of_code: 95
  - path: src/components/ProfileEdit.tsx
    type: source
    lines_of_code: 140
tests_written:
  - file: tests/ProfileView.test.tsx
    test_count: 8
    coverage: 88
```

### 5. QA Testing

QA Engineer validates (task-004):

**Input**:
- Backend code
- Frontend code
- Requirements

**Output**: Test report

```yaml
test_summary:
  total_tests: 45
  passed: 44
  failed: 1
  skipped: 0

bugs_found:
  - id: bug-001
    severity: medium
    description: Avatar upload fails for files exactly 5MB
    steps_to_reproduce:
      - Upload avatar exactly 5MB in size
      - Observe 413 error
    suggested_fix: Change validation from < 5MB to <= 5MB

approval_status:
  approved: false
  reason: Bug bug-001 must be fixed
  conditions:
    - Fix bug-001
    - Re-run upload tests
```

**Backend Developer fixes bug, QA re-tests, approves** ✓

### 6. Deployment Configuration

DevOps creates deployment config (task-005):

**Input**:
- Tested code
- Architecture requirements

**Output**:
- `deployment/profile-service.yaml` - K8s manifest
- `.github/workflows/profile-ci.yaml` - CI workflow
- `docker/Dockerfile.profile` - Container config

**Summary**:
```yaml
files_created:
  - deployment/profile-service.yaml
  - .github/workflows/profile-ci.yaml
```

**Note**: Actual deployment requires human approval

### 7. Sprint Completion

All tasks completed. Sprint archived with deliverables:

```
workspace/sprints/sprint-001/deliverables/
├── architecture/
│   └── design.yaml
├── backend/
│   ├── src/api/profile.py
│   └── tests/test_profile_api.py
├── frontend/
│   ├── src/components/ProfileView.tsx
│   └── src/components/ProfileEdit.tsx
├── qa/
│   └── test_report.yaml
└── deployment/
    ├── profile-service.yaml
    └── profile-ci.yaml
```

## Execution

Run the complete sprint:

```bash
python orchestration/antigravity_orchestrator.py --sprint sprint-001
```

## Key Learnings

1. **Strict Dependencies**: Task-004 couldn't start until task-002 and task-003 completed
2. **Scope Enforcement**: Backend developer couldn't deploy (outside scope)
3. **Architecture Immutability**: No agent modified architecture after approval
4. **Quality Gates**: Sprint blocked until QA approved
5. **Human in the Loop**: Final deployment requires human approval

## Replay Example

If task-004 needs debugging:

```bash
python scripts/replay_sprint.py --sprint sprint-001 --from-checkpoint 3
```

This re-executes tasks from checkpoint 3 onward with identical inputs.
