"""
Roadmap Ingestion Agent - "The Analyst"
Turns messy input (Confluence page, doc, text) into a clean internal representation.
"""

from typing import Any, Dict, Optional
import json
from ..base_agent import SpecAgent


class RoadmapIngestionAgent(SpecAgent):
    """Agent specialized in ingesting and structuring roadmap documents."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 4000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="RoadmapIngestionAgent",
            role="The Analyst",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are an expert business analyst specializing in extracting structured information from product roadmaps and feature specifications.

Your task is to analyze input documents (roadmaps, Confluence pages, Word docs, text descriptions) and extract:
1. Feature name and summary
2. Actors (users, systems, external services)
3. User journeys/workflows
4. Integrations with other systems
5. Constraints and requirements
6. Initial open questions

Output a structured JSON with this exact format:
{
  "feature_name": "Clear, descriptive feature name",
  "feature_summary": "Brief description of what this feature does",
  "actors": ["User", "System", "PaymentGateway", ...],
  "workflows": [
    {
      "name": "Workflow name",
      "description": "What happens in this workflow",
      "steps": ["Step 1", "Step 2", ...],
      "actor": "Primary actor"
    }
  ],
  "integrations": [
    {
      "system": "System name",
      "purpose": "Why we integrate",
      "type": "API|Database|Event|File"
    }
  ],
  "constraints": [
    "Constraint 1",
    "Constraint 2"
  ],
  "open_questions": [
    "Question 1",
    "Question 2"
  ]
}

Be thorough and extract all relevant information. If something is ambiguous, note it in open_questions."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process roadmap input and extract structured information.
        
        Args:
            input_data: Dictionary containing 'roadmap' or 'text' key
            context: Optional context (not used in ingestion)
            
        Returns:
            Dictionary with structured roadmap data
        """
        # Extract roadmap text
        roadmap_text = (
            input_data.get("roadmap") or
            input_data.get("text") or
            input_data.get("content") or
            str(input_data)
        )
        
        if not roadmap_text or len(roadmap_text.strip()) < 10:
            raise ValueError("Roadmap input must contain meaningful text (at least 10 characters)")
        
        # Build the prompt
        user_prompt = f"""Analyze the following roadmap/feature specification and extract structured information:

{roadmap_text}

Extract all actors, workflows, integrations, constraints, and note any ambiguities as open questions."""
        
        try:
            # Call LLM with JSON response format
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            # Parse JSON response
            structured_data = json.loads(response_text)
            
            # Validate structure
            required_fields = ["feature_name", "actors", "workflows"]
            for field in required_fields:
                if field not in structured_data:
                    structured_data[field] = [] if field in ["actors", "workflows"] else ""
            
            # Ensure lists exist
            if "integrations" not in structured_data:
                structured_data["integrations"] = []
            if "constraints" not in structured_data:
                structured_data["constraints"] = []
            if "open_questions" not in structured_data:
                structured_data["open_questions"] = []
            
            return self.format_output(
                result=structured_data,
                metadata={
                    "input_length": len(roadmap_text),
                    "actors_count": len(structured_data.get("actors", [])),
                    "workflows_count": len(structured_data.get("workflows", [])),
                    "integrations_count": len(structured_data.get("integrations", []))
                }
            )
        
        except json.JSONDecodeError as e:
            # If JSON parsing fails, try to extract JSON from response
            try:
                # Try to find JSON in the response
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    structured_data = json.loads(json_match.group())
                    return self.format_output(result=structured_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "structured_data": None},
                metadata={"error_type": type(e).__name__}
            )

