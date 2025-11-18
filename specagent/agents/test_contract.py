"""
Test & Contract Agent - "The QA Engineer"
Turns spec into tests/contracts with Given/When/Then scenarios.
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class TestContractAgent(SpecAgent):
    """Agent specialized in generating test cases and contract tests."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 5000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="TestContractAgent",
            role="The QA Engineer",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are an expert QA engineer specializing in test case generation and contract testing.

Your task is to generate comprehensive test cases from a detailed specification, including:
1. Given/When/Then scenarios (BDD format)
2. API contract tests
3. Unit test outlines
4. Integration test scenarios
5. Edge case and error scenario tests

Output a structured JSON:
{
  "test_scenarios": [
    {
      "id": "TC1",
      "name": "Test case name",
      "type": "happy_path|edge_case|error_case|integration",
      "given": "Initial state/context",
      "when": "Action or event",
      "then": "Expected outcome",
      "priority": "high|medium|low",
      "tags": ["tag1", "tag2"]
    }
  ],
  "api_contract_tests": [
    {
      "endpoint": "/api/endpoint",
      "method": "GET|POST|PUT|DELETE",
      "test_cases": [
        {
          "name": "Test name",
          "request": {
            "body": {},
            "headers": {},
            "params": {}
          },
          "expected_response": {
            "status": 200,
            "body": {}
          },
          "scenario": "What this tests"
        }
      ]
    }
  ],
  "unit_test_outlines": [
    {
      "component": "Component name",
      "test_methods": [
        {
          "name": "test_method_name",
          "description": "What it tests",
          "setup": "Setup steps",
          "assertions": ["Assertion 1", "Assertion 2"]
        }
      ]
    }
  ],
  "integration_test_scenarios": [
    {
      "name": "Integration scenario",
      "description": "What this tests",
      "systems_involved": ["System1", "System2"],
      "steps": ["Step 1", "Step 2"],
      "expected_outcome": "Expected result"
    }
  ],
  "summary": {
    "total_scenarios": 0,
    "by_type": {},
    "api_tests_count": 0
  }
}

Be thorough. Cover happy paths, edge cases, error scenarios, and integration points. Focus on testability and clarity."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate test cases and contract tests from specification.
        
        Args:
            input_data: Dictionary containing detailed specification (from SpecSynthesisAgent)
            context: Optional context
            
        Returns:
            Dictionary with test scenarios and contract tests
        """
        # Extract spec data
        spec_data = None
        if isinstance(input_data, dict):
            if "result" in input_data:
                spec_data = input_data.get("result")
            else:
                spec_data = input_data
        
        if not spec_data:
            raise ValueError("Specification data is required to generate tests")
        
        # Build the prompt
        spec_json = json.dumps(spec_data, indent=2)
        
        user_prompt = f"""Generate comprehensive test cases from the following specification:

{spec_json}

Generate:
1. Given/When/Then scenarios covering all workflows
2. API contract tests for all endpoints
3. Unit test outlines for key components
4. Integration test scenarios
5. Edge case and error scenario tests

Focus on testability, clarity, and coverage of all states, transitions, and error paths."""
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            test_data = json.loads(response_text)
            
            # Validate and enhance structure
            if "test_scenarios" not in test_data:
                test_data["test_scenarios"] = []
            if "api_contract_tests" not in test_data:
                test_data["api_contract_tests"] = []
            if "unit_test_outlines" not in test_data:
                test_data["unit_test_outlines"] = []
            if "integration_test_scenarios" not in test_data:
                test_data["integration_test_scenarios"] = []
            
            # Calculate summary if not present
            if "summary" not in test_data:
                by_type = {}
                for scenario in test_data["test_scenarios"]:
                    test_type = scenario.get("type", "other")
                    by_type[test_type] = by_type.get(test_type, 0) + 1
                
                test_data["summary"] = {
                    "total_scenarios": len(test_data["test_scenarios"]),
                    "by_type": by_type,
                    "api_tests_count": len(test_data["api_contract_tests"])
                }
            
            return self.format_output(
                result=test_data,
                metadata={
                    "total_scenarios": test_data["summary"]["total_scenarios"],
                    "api_tests_count": test_data["summary"]["api_tests_count"],
                    "unit_test_components": len(test_data["unit_test_outlines"]),
                    "integration_scenarios": len(test_data["integration_test_scenarios"])
                }
            )
        
        except json.JSONDecodeError as e:
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    test_data = json.loads(json_match.group())
                    return self.format_output(result=test_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "tests": None},
                metadata={"error_type": type(e).__name__}
            )

