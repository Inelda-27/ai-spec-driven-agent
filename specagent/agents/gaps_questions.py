"""
Gaps & Questions Agent - "The Interrogator"
Finds ambiguity and generates clarifying questions.
"""

from typing import Any, Dict, Optional, List
import json
from ..base_agent import SpecAgent


class GapsQuestionsAgent(SpecAgent):
    """Agent specialized in finding gaps and generating clarifying questions."""
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.5,
        max_tokens: int = 3000,
        api_key: Optional[str] = None
    ):
        super().__init__(
            name="GapsQuestionsAgent",
            role="The Interrogator",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key
        )
    
    def get_system_prompt(self) -> str:
        return """You are an expert requirements analyst specializing in identifying ambiguities, gaps, and edge cases in product specifications.

Your task is to analyze structured roadmap data and generate comprehensive clarifying questions grouped by category:
1. Business Rules - Questions about business logic, policies, and decision criteria
2. Edge Cases - Questions about boundary conditions, unusual scenarios
3. Failure Paths - Questions about error handling, timeouts, retries, idempotency
4. Permissions & Security - Questions about access control, authentication, authorization
5. Data & State - Questions about data persistence, state management, consistency
6. Integration - Questions about external system interactions, contracts, SLAs
7. Performance & Scale - Questions about load, latency, throughput requirements
8. Time & Concurrency - Questions about timezones, race conditions, concurrent operations

Output a structured JSON with this format:
{
  "questions": [
    {
      "id": "Q1",
      "category": "Business Rules|Edge Cases|Failure Paths|Permissions & Security|Data & State|Integration|Performance & Scale|Time & Concurrency",
      "question": "Clear, specific question",
      "context": "Why this question matters",
      "priority": "high|medium|low"
    }
  ],
  "summary": {
    "total_questions": 0,
    "by_category": {},
    "high_priority_count": 0
  }
}

Be thorough but practical. Focus on questions that, if unanswered, could lead to bugs, rework, or production incidents."""
    
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate clarifying questions from structured roadmap data.
        
        Args:
            input_data: Dictionary containing structured roadmap (from RoadmapIngestionAgent)
            context: Optional context including previous Q&A rounds
            
        Returns:
            Dictionary with questions grouped by category
        """
        # Get structured roadmap data
        roadmap_data = input_data.get("result") if isinstance(input_data, dict) and "result" in input_data else input_data
        
        # Get previous answers if available
        previous_answers = context.get("previous_answers", []) if context else []
        round_number = context.get("round_number", 1) if context else 1
        
        # Build the prompt
        roadmap_json = json.dumps(roadmap_data, indent=2)
        
        user_prompt = f"""Analyze the following structured roadmap and generate clarifying questions:

{roadmap_json}"""
        
        if previous_answers:
            user_prompt += f"""

Previous answers (Round {round_number - 1}):
{json.dumps(previous_answers, indent=2)}

Generate follow-up questions based on the previous answers. Focus on remaining ambiguities and deeper details."""
        else:
            user_prompt += "\n\nGenerate initial clarifying questions to resolve ambiguities and edge cases."
        
        try:
            response_text = self.call_llm(
                system_prompt=self.get_system_prompt(),
                user_prompt=user_prompt,
                response_format="json"
            )
            
            questions_data = json.loads(response_text)
            
            # Validate and enhance structure
            if "questions" not in questions_data:
                questions_data["questions"] = []
            
            # Add IDs if missing
            for idx, q in enumerate(questions_data["questions"]):
                if "id" not in q:
                    q["id"] = f"Q{idx + 1}"
                if "priority" not in q:
                    q["priority"] = "medium"
            
            # Calculate summary if not present
            if "summary" not in questions_data:
                by_category = {}
                high_priority_count = 0
                for q in questions_data["questions"]:
                    cat = q.get("category", "Other")
                    by_category[cat] = by_category.get(cat, 0) + 1
                    if q.get("priority") == "high":
                        high_priority_count += 1
                
                questions_data["summary"] = {
                    "total_questions": len(questions_data["questions"]),
                    "by_category": by_category,
                    "high_priority_count": high_priority_count
                }
            
            return self.format_output(
                result=questions_data,
                metadata={
                    "round_number": round_number,
                    "total_questions": questions_data["summary"]["total_questions"],
                    "high_priority_count": questions_data["summary"]["high_priority_count"]
                }
            )
        
        except json.JSONDecodeError as e:
            # Try to extract JSON from response
            try:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    questions_data = json.loads(json_match.group())
                    return self.format_output(result=questions_data)
                else:
                    raise ValueError(f"Failed to parse JSON response: {e}")
            except Exception:
                raise ValueError(f"Failed to parse agent response as JSON: {e}")
        
        except Exception as e:
            return self.format_output(
                result={"error": str(e), "questions": []},
                metadata={"error_type": type(e).__name__}
            )

