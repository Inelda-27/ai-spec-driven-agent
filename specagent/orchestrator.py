"""
Multi-Agent Orchestrator for SpecAgent Studio
Coordinates the workflow of agents to process roadmaps into specifications.
"""

from typing import Any, Dict, Optional, List
from enum import Enum
import json
from .agents import (
    RoadmapIngestionAgent,
    GapsQuestionsAgent,
    SpecSynthesisAgent,
    TestContractAgent,
    DomainPolicyAgent,
    FormalModelAgent,
    CriticAgent
)


class WorkflowStage(str, Enum):
    """Stages in the specification generation workflow."""
    INGESTION = "ingestion"
    QUESTIONS = "questions"
    DOMAIN_POLICY = "domain_policy"
    SPEC_SYNTHESIS = "spec_synthesis"
    TEST_GENERATION = "test_generation"
    FORMAL_MODEL = "formal_model"
    REVIEW = "review"


class Orchestrator:
    """Orchestrates the multi-agent workflow for specification generation."""
    
    def __init__(
        self,
        model: str = "gpt-4o",
        enable_domain_policy: bool = False,
        enable_formal_model: bool = False,
        enable_review: bool = False,
        api_key: Optional[str] = None
    ):
        """
        Initialize the orchestrator.
        
        Args:
            model: LLM model to use
            enable_domain_policy: Enable domain policy agent (optional)
            enable_formal_model: Enable formal model agent (optional)
            enable_review: Enable critic/review agent (optional)
            api_key: API key for LLM
        """
        self.model = model
        self.enable_domain_policy = enable_domain_policy
        self.enable_formal_model = enable_formal_model
        self.enable_review = enable_review
        self.api_key = api_key
        
        # Initialize agents
        self.ingestion_agent = RoadmapIngestionAgent(
            model=model,
            api_key=api_key
        )
        self.questions_agent = GapsQuestionsAgent(
            model=model,
            api_key=api_key
        )
        self.spec_agent = SpecSynthesisAgent(
            model=model,
            api_key=api_key
        )
        self.test_agent = TestContractAgent(
            model=model,
            api_key=api_key
        )
        
        # Optional agents
        if enable_domain_policy:
            self.domain_agent = DomainPolicyAgent(
                model=model,
                api_key=api_key
            )
        else:
            self.domain_agent = None
        
        if enable_formal_model:
            self.formal_agent = FormalModelAgent(
                model=model,
                api_key=api_key
            )
        else:
            self.formal_agent = None
        
        if enable_review:
            self.critic_agent = CriticAgent(
                model=model,
                api_key=api_key
            )
        else:
            self.critic_agent = None
    
    def process_roadmap(
        self,
        roadmap: str,
        qa_answers: Optional[List[Dict[str, Any]]] = None,
        domain_policy_packs: Optional[List[Dict[str, Any]]] = None,
        stop_at_stage: Optional[WorkflowStage] = None
    ) -> Dict[str, Any]:
        """
        Process a roadmap through the multi-agent workflow.
        
        Args:
            roadmap: Roadmap text/document
            qa_answers: Optional Q&A answers (if questions were already answered)
            domain_policy_packs: Optional domain policy packs
            stop_at_stage: Optional stage to stop at (for incremental processing)
            
        Returns:
            Dictionary with results from all stages
        """
        results = {
            "workflow_stages": [],
            "roadmap": roadmap,
            "ingestion": None,
            "questions": None,
            "domain_policy": None,
            "spec": None,
            "tests": None,
            "formal_model": None,
            "review": None,
            "status": "in_progress"
        }
        
        try:
            # Stage 1: Ingestion
            if stop_at_stage and stop_at_stage == WorkflowStage.INGESTION:
                return results
            
            results["workflow_stages"].append(WorkflowStage.INGESTION.value)
            ingestion_result = self.ingestion_agent.process({"roadmap": roadmap})
            results["ingestion"] = ingestion_result
            
            # Stage 2: Questions - Generate questions first, then check if we should stop
            results["workflow_stages"].append(WorkflowStage.QUESTIONS.value)
            questions_result = self.questions_agent.process(
                ingestion_result,
                context={"round_number": 1, "previous_answers": qa_answers or []}
            )
            results["questions"] = questions_result
            
            # Stop after questions if requested
            if stop_at_stage and stop_at_stage == WorkflowStage.QUESTIONS:
                return results
            
            # Stage 3: Domain Policy (optional)
            if self.enable_domain_policy and not (stop_at_stage and stop_at_stage == WorkflowStage.DOMAIN_POLICY):
                results["workflow_stages"].append(WorkflowStage.DOMAIN_POLICY.value)
                domain_result = self.domain_agent.process(
                    ingestion_result,
                    context={"policy_packs": domain_policy_packs or []}
                )
                results["domain_policy"] = domain_result
                
                # Merge domain constraints into context for spec synthesis
                domain_constraints = domain_result.get("result", {}).get("domain_constraints", [])
                additional_questions = domain_result.get("result", {}).get("additional_questions", [])
            else:
                domain_constraints = []
                additional_questions = []
            
            # Stage 4: Spec Synthesis
            if stop_at_stage and stop_at_stage == WorkflowStage.SPEC_SYNTHESIS:
                return results
            
            results["workflow_stages"].append(WorkflowStage.SPEC_SYNTHESIS.value)
            spec_context = {
                "qa_answers": qa_answers or [],
                "domain_rules": domain_constraints
            }
            spec_result = self.spec_agent.process(ingestion_result, context=spec_context)
            results["spec"] = spec_result
            
            # Stage 5: Test Generation
            if stop_at_stage and stop_at_stage == WorkflowStage.TEST_GENERATION:
                return results
            
            results["workflow_stages"].append(WorkflowStage.TEST_GENERATION.value)
            test_result = self.test_agent.process(spec_result)
            results["tests"] = test_result
            
            # Stage 6: Formal Model (optional)
            if self.enable_formal_model and not (stop_at_stage and stop_at_stage == WorkflowStage.FORMAL_MODEL):
                results["workflow_stages"].append(WorkflowStage.FORMAL_MODEL.value)
                formal_result = self.formal_agent.process(spec_result)
                results["formal_model"] = formal_result
            
            # Stage 7: Review (optional)
            if self.enable_review and not (stop_at_stage and stop_at_stage == WorkflowStage.REVIEW):
                results["workflow_stages"].append(WorkflowStage.REVIEW.value)
                review_context = {"test_data": test_result}
                review_result = self.critic_agent.process(spec_result, context=review_context)
                results["review"] = review_result
            
            results["status"] = "completed"
            return results
        
        except Exception as e:
            results["status"] = "error"
            results["error"] = str(e)
            results["error_type"] = type(e).__name__
            return results
    
    def answer_questions_and_continue(
        self,
        previous_results: Dict[str, Any],
        qa_answers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Continue workflow after questions are answered.
        
        Args:
            previous_results: Results from previous workflow run
            qa_answers: Answers to the questions
            
        Returns:
            Updated results with spec and tests
        """
        # Get ingestion result
        ingestion_result = previous_results.get("ingestion")
        if not ingestion_result:
            raise ValueError("Previous results must include ingestion stage")
        
        # Continue from spec synthesis
        results = {
            "workflow_stages": previous_results.get("workflow_stages", []),
            "roadmap": previous_results.get("roadmap"),
            "ingestion": ingestion_result,
            "questions": previous_results.get("questions"),
            "qa_answers": qa_answers,
            "status": "in_progress"
        }
        
        try:
            # Spec Synthesis with answers
            results["workflow_stages"].append(WorkflowStage.SPEC_SYNTHESIS.value)
            spec_context = {"qa_answers": qa_answers}
            spec_result = self.spec_agent.process(ingestion_result, context=spec_context)
            results["spec"] = spec_result
            
            # Test Generation
            results["workflow_stages"].append(WorkflowStage.TEST_GENERATION.value)
            test_result = self.test_agent.process(spec_result)
            results["tests"] = test_result
            
            # Optional stages
            if self.enable_formal_model:
                results["workflow_stages"].append(WorkflowStage.FORMAL_MODEL.value)
                formal_result = self.formal_agent.process(spec_result)
                results["formal_model"] = formal_result
            
            if self.enable_review:
                results["workflow_stages"].append(WorkflowStage.REVIEW.value)
                review_context = {"test_data": test_result}
                review_result = self.critic_agent.process(spec_result, context=review_context)
                results["review"] = review_result
            
            results["status"] = "completed"
            return results
        
        except Exception as e:
            results["status"] = "error"
            results["error"] = str(e)
            return results

