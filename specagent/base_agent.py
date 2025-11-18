"""
Base agent class for SpecAgent Studio agents.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import os
import openai
import json


class SpecAgent(ABC):
    """Base class for all SpecAgent Studio agents."""
    
    def __init__(
        self,
        name: str,
        role: str,
        model: str = "gpt-4",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize the base agent.
        
        Args:
            name: Agent name (e.g., "RoadmapIngestionAgent")
            role: Agent role description (e.g., "The Analyst")
            model: The LLM model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            api_key: API key for the LLM provider
        """
        self.name = name
        self.role = role
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens or 4000
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("API key must be provided or set in OPENAI_API_KEY environment variable")
        
        self.client = openai.OpenAI(api_key=self.api_key)
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent."""
        pass
    
    @abstractmethod
    def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process input data and return results.
        
        Args:
            input_data: The input data to process
            context: Optional context from previous agents
            
        Returns:
            Dictionary containing the processed results
        """
        pass
    
    def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[str] = None
    ) -> str:
        """
        Make a call to the LLM.
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            response_format: Optional format constraint ("json" for JSON responses)
            
        Returns:
            LLM response text
        """
        # Always add JSON instruction if JSON format is requested
        if response_format == "json":
            user_prompt = user_prompt + "\n\nIMPORTANT: You must respond with valid JSON only. Do not include any markdown formatting, code blocks, or text outside of the JSON object. Return only the JSON object."
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        # Try with JSON mode first, but catch error and retry without it if needed
        if response_format == "json":
            # Only use JSON mode for models that likely support it
            json_supported_models = ["gpt-4", "gpt-4-turbo", "gpt-4o", "gpt-4o-mini"]
            model_supports_json = any(self.model.startswith(m) for m in json_supported_models)
            
            if model_supports_json:
                try:
                    kwargs["response_format"] = {"type": "json_object"}
                    response = self.client.chat.completions.create(**kwargs)
                    return response.choices[0].message.content
                except Exception as e:
                    # If JSON mode fails, retry without it (rely on prompt instructions)
                    if "response_format" in str(e) or "json_object" in str(e):
                        kwargs.pop("response_format", None)
                        response = self.client.chat.completions.create(**kwargs)
                        return response.choices[0].message.content
                    else:
                        raise
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    def format_output(
        self,
        result: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format the output with agent metadata.
        
        Args:
            result: The raw result from processing
            metadata: Optional metadata to include
            
        Returns:
            Formatted dictionary
        """
        output = {
            "agent": self.name,
            "role": self.role,
            "result": result,
            "model": self.model
        }
        
        if metadata:
            output["metadata"] = metadata
        
        return output

