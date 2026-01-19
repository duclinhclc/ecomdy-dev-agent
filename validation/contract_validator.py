"""
Contract Validator Module

Validates agent outputs against their JSON Schema contracts.
"""

import json
import jsonschema
from typing import Dict, Any, List, Tuple
from pathlib import Path


class ContractValidator:
    """Validates agent outputs against their declared contracts."""
    
    def __init__(self, contracts_dir: str = "agents/contracts"):
        """
        Initialize ContractValidator.
        
        Args:
            contracts_dir: Directory containing JSON Schema contract files
        """
        self.contracts_dir = Path(contracts_dir)
        self.schemas: Dict[str, Dict] = {}
        self._load_schemas()
    
    def _load_schemas(self) -> None:
        """Load all JSON Schema files from contracts directory."""
        if not self.contracts_dir.exists():
            print(f"⚠ Contracts directory not found: {self.contracts_dir}")
            return
        
        for schema_file in self.contracts_dir.glob("*.json"):
            agent_name = schema_file.stem.replace("_output", "").replace("_input", "")
            with open(schema_file, 'r') as f:
                self.schemas[schema_file.stem] = json.load(f)
        
        print(f"✓ Loaded {len(self.schemas)} contract schemas")
    
    def validate(
        self,
        agent_id: str,
        output: Dict[str, Any],
        contract_type: str = "output"
    ) -> Tuple[bool, List[str]]:
        """
        Validate agent output against its contract.
        
        Args:
            agent_id: Agent identifier
            output: Agent output to validate
            contract_type: Type of contract ('output' or 'input')
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        schema_key = f"{agent_id}_{contract_type}"
        
        if schema_key not in self.schemas:
            return (False, [f"No {contract_type} schema found for agent '{agent_id}'"])
        
        schema = self.schemas[schema_key]
        errors = []
        
        try:
            jsonschema.validate(instance=output, schema=schema)
            print(f"✓ {agent_id} output validated successfully")
            return (True, [])
        except jsonschema.ValidationError as e:
            error_msg = self._format_validation_error(e)
            errors.append(error_msg)
            print(f"✗ Validation failed for {agent_id}:")
            print(f"  {error_msg}")
            return (False, errors)
        except jsonschema.SchemaError as e:
            errors.append(f"Schema error: {str(e)}")
            return (False, errors)
    
    def _format_validation_error(self, error: jsonschema.ValidationError) -> str:
        """
        Format validation error in human-readable form.
        
        Args:
            error: jsonschema ValidationError
        
        Returns:
            Formatted error message
        """
        path = " -> ".join(str(p) for p in error.absolute_path) if error.absolute_path else "root"
        return f"At '{path}': {error.message}"
    
    def validate_batch(
        self,
        validations: List[Tuple[str, Dict[str, Any]]]
    ) -> Dict[str, Tuple[bool, List[str]]]:
        """
        Validate multiple agent outputs.
        
        Args:
            validations: List of (agent_id, output) tuples
        
        Returns:
            Dictionary mapping agent_id to validation results
        """
        results = {}
        for agent_id, output in validations:
            results[agent_id] = self.validate(agent_id, output)
        return results
    
    def get_schema(self, agent_id: str, contract_type: str = "output") -> Dict[str, Any]:
        """
        Get the schema for an agent's contract.
        
        Args:
            agent_id: Agent identifier
            contract_type: Type of contract ('output' or 'input')
        
        Returns:
            JSON Schema dictionary
        """
        schema_key = f"{agent_id}_{contract_type}"
        return self.schemas.get(schema_key, {})
    
    def list_required_fields(self, agent_id: str, contract_type: str = "output") -> List[str]:
        """
        Get list of required fields for an agent's contract.
        
        Args:
            agent_id: Agent identifier
            contract_type: Type of contract
        
        Returns:
            List of required field names
        """
        schema = self.get_schema(agent_id, contract_type)
        return schema.get("required", [])


if __name__ == "__main__":
    # Example usage
    validator = ContractValidator()
    
    # Test valid output
    print("=== Testing Valid Output ===\n")
    
    valid_pm_output = {
        "sprint_id": "sprint-001",
        "sprint_name": "User Authentication",
        "goals": ["Implement JWT authentication", "Add login/signup UI"],
        "success_criteria": ["All auth endpoints functional", "UI tests passing"],
        "tasks": [
            {
                "id": "task-001",
                "title": "Design auth architecture",
                "description": "Design the authentication system architecture",
                "agent": "architect",
                "priority": "high",
                "estimated_complexity": 7
            }
        ],
        "agent_metadata": {
            "agent_id": "product_manager",
            "execution_time": 12.5,
            "status": "completed"
        }
    }
    
    is_valid, errors = validator.validate("product_manager", valid_pm_output)
    print(f"Valid: {is_valid}")
    
    # Test invalid output
    print("\n=== Testing Invalid Output ===\n")
    
    invalid_output = {
        "sprint_id": "invalid-id",  # Wrong pattern
        "sprint_name": "Auth",
        # Missing required fields
    }
    
    is_valid, errors = validator.validate("product_manager", invalid_output)
    print(f"Valid: {is_valid}")
    if errors:
        print("Errors:")
        for error in errors:
            print(f"  - {error}")
    
    # List required fields
    print("\n=== Required Fields ===\n")
    required = validator.list_required_fields("product_manager")
    print(f"Product Manager required fields: {', '.join(required)}")
