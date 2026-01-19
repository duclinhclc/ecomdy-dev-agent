#!/bin/bash
# Initialize workspace structure and dependencies

echo "Initializing Multi-Agent Framework Workspace..."
echo "============================================="
echo ""

# Create workspace structure
echo "→ Creating workspace directory structure..."

mkdir -p workspace/_templates
mkdir -p workspace/sprints

# Create template files
echo "→ Creating YAML templates..."

cat > workspace/_templates/sprint.yaml << 'EOF'
sprint_id: ""
name: ""
requirements: ""
goals: []
success_criteria: []
tasks: []
created_at: ""
architecture_approved: false
status: planning
EOF

cat > workspace/_templates/task_assignment.yaml << 'EOF'
task_id: ""
sprint_id: ""
title: ""
description: ""
assigned_agent: ""
dependencies: []
priority: medium
expected_outputs: []
status: pending
created_at: ""
EOF

cat > workspace/_templates/task_state.yaml << 'EOF'
task_id: ""
status: pending
assigned_to: ""
created_at: ""
updated_at: ""
attempts: 0
checkpoints: []
EOF

# Check for Python
echo "→ Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 not found. Please install Python 3.8 or later."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Install dependencies
echo "→ Installing Python dependencies..."
pip3 install -q pyyaml jsonschema 2>/dev/null || echo "⚠ Could not install dependencies. Please run: pip install pyyaml jsonschema"

# Make scripts executable
echo "→ Making scripts executable..."
chmod +x scripts/*.py scripts/*.sh 2>/dev/null || true

echo ""
echo "============================================="
echo "✓ Workspace initialized successfully!"
echo "============================================="
echo ""
echo "Structure created:"
echo "  workspace/"
echo "    ├── _templates/       (YAML templates)"
echo "    └── sprints/          (Sprint workspaces)"
echo ""
echo "Next steps:"
echo "  1. Create a sprint:"
echo "     python scripts/start_sprint.py --requirements 'Your requirements' --name 'Sprint Name'"
echo ""
echo "  2. Execute sprint:"
echo "     python orchestration/antigravity_orchestrator.py"
echo ""
