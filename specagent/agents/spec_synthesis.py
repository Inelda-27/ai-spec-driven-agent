"""
Spec Synthesis Agent - "The Architect"
Generates the formal-ish spec with states, transitions, invariants, and diagrams.
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class SpecSynthesisAgent(SpecAgent):
    """Agent specialized in synthesizing detailed specifications."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.4,
        max_tokens: int = 6000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="SpecSynthesisAgent",
            role="The Architect",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are an expert software architect specializing in creating precise, formal specifications.

Your task is to synthesize a comprehensive specification from:
- Structured roadmap data
- Q&A answers
- Domain rules and constraints

Output a detailed specification in JSON format:
{
  "feature_name": "Feature name",
  "domain_model": {
    "entities": [
      {
        "name": "Entity name",
        "attributes": ["attr1", "attr2"],
        "relationships": ["relates to Entity2"]
      }
    ],
    "value_objects": [
      {
        "name": "ValueObject name",
        "properties": ["prop1", "prop2"]
      }
    ]
  },
  "states": [
    {
      "name": "State name",
      "description": "What this state represents",
      "invariants": ["Invariant 1", "Invariant 2"]
    }
  ],
  "transitions": [
    {
      "from": "Source state",
      "to": "Target state",
      "trigger": "Event or action",
      "preconditions": ["Precondition 1"],
      "postconditions": ["Postcondition 1"],
      "actor": "Who triggers this"
    }
  ],
  "invariants": [
    "Global invariant 1 (e.g., 'Never double-charge')",
    "Global invariant 2 (e.g., 'Booking cannot be Confirmed and Cancelled simultaneously')"
  ],
  "error_handling": [
    {
      "scenario": "Error scenario",
      "handling": "How to handle it",
      "recovery": "Recovery strategy"
    }
  ],
  "timeout_handling": [
    {
      "operation": "Operation name",
      "timeout": "Timeout duration",
      "behavior": "What happens on timeout"
    }
  ],
  "mermaid_diagrams": {
    "state_diagram": "Mermaid state diagram code",
    "sequence_diagram": "Mermaid sequence diagram code",
    "flow_diagram": "Mermaid flowchart code"
  },
  "api_contracts": [
    {
      "endpoint": "/api/endpoint",
      "method": "GET|POST|PUT|DELETE",
      "request": {
        "body": {},
        "headers": {}
      },
      "response": {
        "success": {},
        "errors": []
      }
    }
  ]
}

Be precise and formal. Include all states, transitions, invariants, and error handling. Generate Mermaid diagrams for visualization."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Synthesize detailed specification from roadmap and Q&A.
        
        Args:
            input_data: Dictionary containing structured roadmap and Q&A answers
            context: Optional context including domain rules
            
        Returns:
            Dictionary with detailed specification
        """
        # Extract roadmap data
        roadmap_data = None
        qa_answers = []
        domain_rules = []
        
        if isinstance(input_data, dict):
            # Check if this is output from previous agents
            if "result" in input_data:
                roadmap_data = input_data.get("result")
            else:
                roadmap_data = input_data
        
        if context:
            # Get Q&A answers from context
            if "qa_answers" in context:
                qa_answers = context["qa_answers"]
            elif "previous_answers" in context:
                qa_answers = context["previous_answers"]
            
            # Get domain rules
            if "domain_rules" in context:
                domain_rules = context["domain_rules"]
        
        # Build the prompt
        roadmap_json = json.dumps(roadmap_data, indent=2) if roadmap_data else "{}"
        
        user_prompt = f"""Synthesize a detailed specification from the following structured roadmap:

{roadmap_json}"""
        
        if qa_answers:
            qa_json = json.dumps(qa_answers, indent=2)
            user_prompt += f"""

Q&A Answers:
{qa_json}"""
        
        if domain_rules:
            rules_json = json.dumps(domain_rules, indent=2)
            user_prompt += f"""

Domain Rules:
{rules_json}"""
        
        user_prompt += """

Generate a comprehensive specification with:
- Domain model (entities, value objects)
- States and state transitions
- Preconditions and postconditions
- Invariants (global rules that must always hold)
- Error and timeout handling
- Mermaid diagrams (state diagram, sequence diagram, flowchart)
- API contract definitions"""
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            spec_data = json.loads(response_text)
            
            # Ensure required sections exist
            if "domain_model" not in spec_data:
                spec_data["domain_model"] = {"entities": [], "value_objects": []}
            if "states" not in spec_data:
                spec_data["states"] = []
            if "transitions" not in spec_data:
                spec_data["transitions"] = []
            if "invariants" not in spec_data:
                spec_data["invariants"] = []
            if "mermaid_diagrams" not in spec_data:
                spec_data["mermaid_diagrams"] = {}
            if "api_contracts" not in spec_data:
                spec_data["api_contracts"] = []
            
            return self.format_output(
                result=spec_data,
                metadata={
                    "states_count": len(spec_data.get("states", [])),
                    "transitions_count": len(spec_data.get("transitions", [])),
                    "invariants_count": len(spec_data.get("invariants", [])),
                    "has_diagrams": bool(spec_data.get("mermaid_diagrams", {}))
                }
            )
        
        except json.JSONDecodeError as e:
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    spec_data = json.loads(json_match.group())
                    return self.format_output(result=spec_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "spec": None},
                metadata={"error_type": type(e).__name__}
            )

