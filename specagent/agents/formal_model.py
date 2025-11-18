"""
Formal Model Agent - "The Model Checker Buddy"
Turns spec into machine-checkable formal models (TLA+, state machines).
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class FormalModelAgent(SpecAgent):
    """Agent specialized in generating formal models for verification."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 4000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="FormalModelAgent",
            role="The Model Checker Buddy",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are an expert in formal methods and model checking, specializing in TLA+ and state machine generation.

Your task is to convert a detailed specification into formal models:
1. TLA+ specification stub
2. JSON/YAML state machine definition
3. Property specifications for verification

Output JSON:
{
  "tla_plus_spec": {
    "module": "Module name",
    "constants": ["Constant definitions"],
    "variables": ["Variable definitions"],
    "init": "Initial state predicate",
    "next": "Next state relation",
    "properties": [
      {
        "name": "Property name",
        "type": "safety|liveness",
        "formula": "TLA+ formula"
      }
    ]
  },
  "state_machine": {
    "format": "json|yaml",
    "definition": {
      "states": [],
      "transitions": [],
      "initial_state": "State name",
      "final_states": []
    }
  },
  "verification_notes": [
    "Note 1 about what can be verified",
    "Note 2 about potential issues"
  ]
}

Generate precise, machine-checkable models. Note that this is a stub - full TLA+ specs require careful refinement."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate formal models from specification.
        
        Args:
            input_data: Dictionary containing detailed specification
            context: Optional context
            
        Returns:
            Dictionary with formal models
        """
        # Extract spec data
        spec_data = None
        if isinstance(input_data, dict):
            if "result" in input_data:
                spec_data = input_data.get("result")
            else:
                spec_data = input_data
        
        if not spec_data:
            raise ValueError("Specification data is required to generate formal models")
        
        # Build the prompt
        spec_json = json.dumps(spec_data, indent=2)
        
        user_prompt = f"""Convert the following specification into formal models:

{spec_json}

Generate:
1. TLA+ specification stub (module, constants, variables, init, next, properties)
2. JSON/YAML state machine definition
3. Property specifications for verification

Note: This is a starting point - full formal verification requires refinement."""
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            model_data = json.loads(response_text)
            
            # Ensure structure
            if "tla_plus_spec" not in model_data:
                model_data["tla_plus_spec"] = {}
            if "state_machine" not in model_data:
                model_data["state_machine"] = {}
            if "verification_notes" not in model_data:
                model_data["verification_notes"] = []
            
            return self.format_output(
                result=model_data,
                metadata={
                    "has_tla_spec": bool(model_data.get("tla_plus_spec", {})),
                    "has_state_machine": bool(model_data.get("state_machine", {})),
                    "properties_count": len(model_data.get("tla_plus_spec", {}).get("properties", []))
                }
            )
        
        except json.JSONDecodeError as e:
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    model_data = json.loads(json_match.group())
                    return self.format_output(result=model_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "models": None},
                metadata={"error_type": type(e).__name__}
            )

