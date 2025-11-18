"""
Domain & Policy Agent - "The Company Brain"
Injects company-specific rules and domain knowledge.
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class DomainPolicyAgent(SpecAgent):
    """Agent specialized in applying domain-specific rules and policies."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 3000,
        api_key: Optional[str] = None,
        policy_packs: Optional[list] = None
    ):
        super().__init__(
            name="DomainPolicyAgent",
            role="The Company Brain",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
        self.policy_packs = policy_packs or []
    
    def get_system_prompt(self) -> str:
        return """You are an expert domain analyst specializing in applying company-specific rules, policies, and domain knowledge to specifications.

Your task is to:
1. Analyze the specification against domain policy packs (payments, GDPR, SLAs, etc.)
2. Identify where domain rules apply
3. Generate additional questions or constraints
4. Suggest domain-specific validations and checks

Output JSON:
{
  "applied_policies": [
    {
      "policy_pack": "Policy pack name",
      "applicable_rules": [
        {
          "rule": "Rule name",
          "description": "What this rule means",
          "applies_to": "What part of spec this affects",
          "constraint": "Specific constraint to add"
        }
      ]
    }
  ],
  "additional_questions": [
    {
      "question": "Domain-specific question",
      "category": "Policy|Compliance|SLA|Security",
      "reason": "Why this question matters"
    }
  ],
  "domain_constraints": [
    "Constraint 1",
    "Constraint 2"
  ],
  "validation_checks": [
    {
      "check": "Validation check name",
      "description": "What to validate",
      "severity": "high|medium|low"
    }
  ]
}

Focus on practical, enforceable constraints that prevent production issues."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Apply domain policies to the specification.
        
        Args:
            input_data: Dictionary containing specification or roadmap
            context: Optional context including policy packs
            
        Returns:
            Dictionary with applied policies and constraints
        """
        # Get policy packs from context or instance
        policy_packs = context.get("policy_packs", []) if context else self.policy_packs
        
        # Extract spec/roadmap data
        spec_data = None
        if isinstance(input_data, dict):
            if "result" in input_data:
                spec_data = input_data.get("result")
            else:
                spec_data = input_data
        
        # Build the prompt
        spec_json = json.dumps(spec_data, indent=2) if spec_data else "{}"
        
        user_prompt = f"""Analyze the following specification and apply domain policies:

{spec_json}"""
        
        if policy_packs:
            packs_json = json.dumps(policy_packs, indent=2)
            user_prompt += f"""

Available Policy Packs:
{packs_json}

Apply relevant policies and generate constraints and validation checks."""
        else:
            user_prompt += """

Apply common domain policies (payments, GDPR, SLAs, security) and generate relevant constraints and questions."""
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            policy_data = json.loads(response_text)
            
            # Ensure structure
            if "applied_policies" not in policy_data:
                policy_data["applied_policies"] = []
            if "additional_questions" not in policy_data:
                policy_data["additional_questions"] = []
            if "domain_constraints" not in policy_data:
                policy_data["domain_constraints"] = []
            if "validation_checks" not in policy_data:
                policy_data["validation_checks"] = []
            
            return self.format_output(
                result=policy_data,
                metadata={
                    "policies_applied": len(policy_data["applied_policies"]),
                    "additional_questions_count": len(policy_data["additional_questions"]),
                    "constraints_count": len(policy_data["domain_constraints"])
                }
            )
        
        except json.JSONDecodeError as e:
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    policy_data = json.loads(json_match.group())
                    return self.format_output(result=policy_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "policies": None},
                metadata={"error_type": type(e).__name__}
            )

