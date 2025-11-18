"""
FastAPI server for SpecAgent Studio.
Exposes multi-agent specification generation endpoints.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, Optional, List
import sys
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Add paths to import specagent
base_paths = [
    os.path.join(os.path.dirname(__file__), '..'),  # Local development (parent dir)
    '/app',  # Docker container
]

for base_path in base_paths:
    if base_path not in sys.path and os.path.exists(base_path):
        sys.path.insert(0, base_path)

from specagent.orchestrator import Orchestrator, WorkflowStage

# Thread pool for running synchronous LLM calls
executor = ThreadPoolExecutor(max_workers=10)

app = FastAPI(
    title="SpecAgent Studio API",
    version="1.0.0",
    description="Multi-Agent System for Specification Generation"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RoadmapRequest(BaseModel):
    """Request model for roadmap processing."""
    roadmap: str
    model: Optional[str] = "gpt-4o"
    enable_domain_policy: Optional[bool] = False
    enable_formal_model: Optional[bool] = False
    enable_review: Optional[bool] = False
    stop_at_stage: Optional[str] = None


class QnAAnswerRequest(BaseModel):
    """Request model for Q&A answers."""
    question_id: str
    answer: str
    category: Optional[str] = None


class ContinueWorkflowRequest(BaseModel):
    """Request model to continue workflow after Q&A."""
    previous_results: Dict[str, Any]
    qa_answers: List[Dict[str, Any]]


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "SpecAgent Studio API",
        "version": "1.0.0",
        "description": "Multi-Agent System for Specification Generation",
        "endpoints": {
            "process_roadmap": "/api/v1/process-roadmap",
            "continue_workflow": "/api/v1/continue-workflow",
            "health": "/health",
            "about": "/about",
            "agents": "/api/v1/agents"
        },
        "agents": [
            "RoadmapIngestionAgent (The Analyst)",
            "GapsQuestionsAgent (The Interrogator)",
            "SpecSynthesisAgent (The Architect)",
            "TestContractAgent (The QA Engineer)",
            "DomainPolicyAgent (The Company Brain) - Optional",
            "FormalModelAgent (The Model Checker Buddy) - Optional",
            "CriticAgent (The Senior Engineer) - Optional"
        ]
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "specagent-studio",
        "api_key_configured": bool(os.getenv("OPENAI_API_KEY"))
    }


@app.get("/about")
async def about():
    """About endpoint with tech stack information."""
    return {
        "service": "SpecAgent Studio",
        "version": "1.0.0",
        "description": "Multi-Agent System for Specification Generation",
        "tech_stack": {
            "backend": [
                {
                    "name": "Python 3.11",
                    "description": "Core programming language",
                    "category": "Language"
                },
                {
                    "name": "FastAPI",
                    "description": "Modern web framework for building APIs",
                    "category": "Framework"
                },
                {
                    "name": "Uvicorn",
                    "description": "ASGI server for FastAPI",
                    "category": "Server"
                },
                {
                    "name": "Pydantic",
                    "description": "Data validation using Python type annotations",
                    "category": "Validation"
                },
                {
                    "name": "OpenAI API",
                    "description": "LLM provider for agent interactions",
                    "category": "AI/ML"
                },
                {
                    "name": "Python-dotenv",
                    "description": "Environment variable management",
                    "category": "Configuration"
                },
                {
                    "name": "httpx",
                    "description": "HTTP client library",
                    "category": "HTTP Client"
                },
                {
                    "name": "pydantic-settings",
                    "description": "Settings management",
                    "category": "Configuration"
                }
            ],
            "frontend": [
                {
                    "name": "React 18",
                    "description": "UI library",
                    "category": "Framework"
                },
                {
                    "name": "Vite",
                    "description": "Build tool and dev server",
                    "category": "Build Tool"
                },
                {
                    "name": "Axios",
                    "description": "HTTP client for API requests",
                    "category": "HTTP Client"
                },
                {
                    "name": "Tailwind CSS",
                    "description": "Utility-first CSS framework",
                    "category": "Styling"
                },
                {
                    "name": "PostCSS",
                    "description": "CSS processing",
                    "category": "Build Tool"
                },
                {
                    "name": "Autoprefixer",
                    "description": "CSS vendor prefixing",
                    "category": "Build Tool"
                }
            ],
            "infrastructure": [
                {
                    "name": "Docker",
                    "description": "Containerization",
                    "category": "Containerization"
                },
                {
                    "name": "Docker Compose",
                    "description": "Multi-container orchestration",
                    "category": "Orchestration"
                },
                {
                    "name": "Node.js 18",
                    "description": "JavaScript runtime for frontend build",
                    "category": "Runtime"
                }
            ],
            "ai_ml": [
                {
                    "name": "OpenAI GPT-4",
                    "description": "Large language model for agent reasoning",
                    "category": "LLM"
                },
                {
                    "name": "Multi-Agent Architecture",
                    "description": "Specialized agents for different tasks",
                    "category": "Architecture"
                }
            ]
        },
        "architecture": {
            "pattern": "Multi-Agent System",
            "agents": [
                {
                    "name": "RoadmapIngestionAgent",
                    "role": "The Analyst",
                    "required": True
                },
                {
                    "name": "GapsQuestionsAgent",
                    "role": "The Interrogator",
                    "required": True
                },
                {
                    "name": "SpecSynthesisAgent",
                    "role": "The Architect",
                    "required": True
                },
                {
                    "name": "TestContractAgent",
                    "role": "The QA Engineer",
                    "required": True
                },
                {
                    "name": "DomainPolicyAgent",
                    "role": "The Company Brain",
                    "required": False
                },
                {
                    "name": "FormalModelAgent",
                    "role": "The Model Checker Buddy",
                    "required": False
                },
                {
                    "name": "CriticAgent",
                    "role": "The Senior Engineer",
                    "required": False
                }
            ]
        }
    }


@app.post("/api/v1/process-roadmap")
async def process_roadmap(request: RoadmapRequest):
    """
    Process a roadmap through the multi-agent workflow.
    
    Example:
    {
        "roadmap": "Feature: User can book a charging session...",
        "model": "gpt-4",
        "enable_domain_policy": false,
        "enable_formal_model": false,
        "enable_review": false
    }
    """
    import time
    start_time = time.time()
    
    try:
        # Parse stop_at_stage if provided
        stop_at_stage = None
        if request.stop_at_stage:
            try:
                stop_at_stage = WorkflowStage(request.stop_at_stage)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid stop_at_stage: {request.stop_at_stage}. Valid values: {[s.value for s in WorkflowStage]}"
                )
        
        # Create orchestrator
        orchestrator = Orchestrator(
            model=request.model or "gpt-4",
            enable_domain_policy=request.enable_domain_policy or False,
            enable_formal_model=request.enable_formal_model or False,
            enable_review=request.enable_review or False,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Run the workflow in a thread pool
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            orchestrator.process_roadmap,
            request.roadmap,
            None,  # qa_answers
            None,  # domain_policy_packs
            stop_at_stage
        )
        
        execution_time = int((time.time() - start_time) * 1000)
        result["execution_time_ms"] = execution_time
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/continue-workflow")
async def continue_workflow(request: ContinueWorkflowRequest):
    """
    Continue workflow after questions are answered.
    
    Example:
    {
        "previous_results": {...},
        "qa_answers": [
            {"question_id": "Q1", "answer": "Yes, we need SCA", "category": "Security"},
            ...
        ]
    }
    """
    import time
    start_time = time.time()
    
    try:
        # Create orchestrator (use same settings from previous results if available)
        orchestrator = Orchestrator(
            model="gpt-4",  # Could be extracted from previous_results
            enable_domain_policy=request.previous_results.get("domain_policy") is not None,
            enable_formal_model=request.previous_results.get("formal_model") is not None,
            enable_review=request.previous_results.get("review") is not None,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Continue workflow
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            orchestrator.answer_questions_and_continue,
            request.previous_results,
            request.qa_answers
        )
        
        execution_time = int((time.time() - start_time) * 1000)
        result["execution_time_ms"] = execution_time
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/agents")
async def list_agents():
    """List available agents and their roles."""
    return {
        "agents": [
            {
                "name": "RoadmapIngestionAgent",
                "role": "The Analyst",
                "description": "Turns messy input into structured roadmap data",
                "required": True
            },
            {
                "name": "GapsQuestionsAgent",
                "role": "The Interrogator",
                "description": "Finds ambiguity and generates clarifying questions",
                "required": True
            },
            {
                "name": "SpecSynthesisAgent",
                "role": "The Architect",
                "description": "Generates detailed specification with states, transitions, invariants",
                "required": True
            },
            {
                "name": "TestContractAgent",
                "role": "The QA Engineer",
                "description": "Generates test cases and contract tests",
                "required": True
            },
            {
                "name": "DomainPolicyAgent",
                "role": "The Company Brain",
                "description": "Injects company-specific rules and domain knowledge",
                "required": False
            },
            {
                "name": "FormalModelAgent",
                "role": "The Model Checker Buddy",
                "description": "Generates formal models (TLA+, state machines)",
                "required": False
            },
            {
                "name": "CriticAgent",
                "role": "The Senior Engineer",
                "description": "Reviews spec for sanity, contradictions, and issues",
                "required": False
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

