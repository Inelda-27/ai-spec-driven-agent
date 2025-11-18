"""
Critic / Reviewer Agent - "The Senior Engineer"
Reviews the spec for sanity, contradictions, and issues.
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class CriticAgent(SpecAgent):
    """Agent specialized in reviewing and critiquing specifications."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.5,
        max_tokens: int = 4000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="CriticAgent",
            role="The Senior Engineer",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are a senior software engineer and technical reviewer specializing in specification review.

Your task is to review a specification and identify:
1. Contradictions and inconsistencies
2. Missing states or transitions
3. Unreachable states
4. Performance concerns
5. Security issues
6. Scalability problems
7. Missing error handling
8. Ambiguities that could lead to bugs

Output JSON:
{
  "review_summary": {
    "overall_quality": "excellent|good|needs_improvement|poor",
    "critical_issues": 0,
    "warnings": 0,
    "suggestions": 0
  },
  "issues": [
    {
      "severity": "critical|warning|suggestion",
      "category": "Contradiction|Missing State|Unreachable State|Performance|Security|Scalability|Error Handling|Ambiguity",
      "description": "Clear description of the issue",
      "location": "Where in the spec this occurs",
      "recommendation": "How to fix it"
    }
  ],
  "strengths": [
    "Strength 1",
    "Strength 2"
  ],
  "review_notes": "Overall review notes (like a PR review comment)"
}

Be thorough but constructive. Focus on issues that could lead to production incidents."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Review and critique the specification.
        
        Args:
            input_data: Dictionary containing specification and tests
            context: Optional context
            
        Returns:
            Dictionary with review findings
        """
        # Extract spec and test data
        spec_data = None
        test_data = None
        
        if isinstance(input_data, dict):
            if "result" in input_data:
                spec_data = input_data.get("result")
            else:
                spec_data = input_data
        
        # Try to get test data from context
        if context and "test_data" in context:
            test_data = context["test_data"]
        
        # Build the prompt
        spec_json = json.dumps(spec_data, indent=2) if spec_data else "{}"
        
        user_prompt = f"""Review the following specification for issues:

{spec_json}"""
        
        if test_data:
            test_json = json.dumps(test_data, indent=2)
            user_prompt += f"""

Related test cases:
{test_json}

Review both the spec and tests for consistency and completeness."""
        
        user_prompt += """

Identify contradictions, missing states, unreachable states, performance issues, security concerns, and ambiguities."""
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            review_data = json.loads(response_text)
            
            # Ensure structure
            if "review_summary" not in review_data:
                review_data["review_summary"] = {
                    "overall_quality": "unknown",
                    "critical_issues": 0,
                    "warnings": 0,
                    "suggestions": 0
                }
            if "issues" not in review_data:
                review_data["issues"] = []
            if "strengths" not in review_data:
                review_data["strengths"] = []
            if "review_notes" not in review_data:
                review_data["review_notes"] = ""
            
            # Calculate summary if needed
            if review_data["review_summary"]["critical_issues"] == 0:
                critical_count = sum(1 for issue in review_data["issues"] if issue.get("severity") == "critical")
                warning_count = sum(1 for issue in review_data["issues"] if issue.get("severity") == "warning")
                suggestion_count = sum(1 for issue in review_data["issues"] if issue.get("severity") == "suggestion")
                
                review_data["review_summary"]["critical_issues"] = critical_count
                review_data["review_summary"]["warnings"] = warning_count
                review_data["review_summary"]["suggestions"] = suggestion_count
            
            return self.format_output(
                result=review_data,
                metadata={
                    "critical_issues": review_data["review_summary"]["critical_issues"],
                    "warnings": review_data["review_summary"]["warnings"],
                    "overall_quality": review_data["review_summary"]["overall_quality"]
                }
            )
        
        except json.JSONDecodeError as e:
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    review_data = json.loads(json_match.group())
                    return self.format_output(result=review_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "review": None},
                metadata={"error_type": type(e).__name__}
            )

