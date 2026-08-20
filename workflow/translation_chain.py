"""Multi-agent workflow orchestration."""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

from providers.gemini import GeminiProvider
from agents.translator import TranslatorAgent
from agents.reviewer import ReviewerAgent
from models.artifacts import (
    TranslationArtifact,
    ReviewStatus,
    WorkflowStatus
)
from models.metrics import WorkflowMetrics

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class TranslationWorkflow:
    """
    Orchestrates the multi-agent translation workflow.
    
    Workflow:
    1. Translator creates initial translation
    2. Reviewer evaluates translation
    3. If APPROVED: workflow completes
    4. If NEEDS_REVISION:
       - Store feedback in artifact
       - Hand back to Translator
       - Translator revises
       - Go to step 2
    5. Repeat until APPROVED or MAX_REVISIONS reached
    """
    
    def __init__(
        self,
        provider: GeminiProvider,
        max_revisions: Optional[int] = None
    ):
        """
        Initialize workflow with agents.
        
        Args:
            provider: Gemini provider for LLM calls.
            max_revisions: Maximum revision iterations. 
                          If None, reads from MAX_REVISIONS env var (default 3).
        """
        self.provider = provider
        self.translator = TranslatorAgent(provider)
        self.reviewer = ReviewerAgent(provider)
        
        self.max_revisions = (
            max_revisions if max_revisions is not None
            else int(os.getenv("MAX_REVISIONS", "3"))
        )
        
        logger.info(f"Workflow initialized with max_revisions={self.max_revisions}")
    
    def execute(
        self,
        original_text: str,
        source_language: str,
        target_language: str
    ) -> tuple[TranslationArtifact, WorkflowStatus, WorkflowMetrics]:
        """
        Execute the multi-agent translation workflow.
        
        Args:
            original_text: Text to translate.
            source_language: Source language name.
            target_language: Target language name.
        
        Returns:
            Tuple of (final_artifact, workflow_status, metrics)
        """
        logger.info("=" * 60)
        logger.info("MULTI-AGENT WORKFLOW STARTED")
        logger.info(f"Translation: {source_language} → {target_language}")
        logger.info(f"Max revisions: {self.max_revisions}")
        logger.info("=" * 60)
        
        # Initialize artifact and metrics
        artifact = TranslationArtifact(
            original_text=original_text,
            source_language=source_language,
            target_language=target_language
        )
        
        metrics = WorkflowMetrics()
        metrics.start()
        
        # Initial translation
        logger.info("\n[TRANSLATOR AGENT] Creating initial translation...")
        artifact, usage = self.translator.translate(artifact)
        metrics.increment_llm_call()
        if usage:
            metrics.add_token_usage(
                usage.get("prompt_tokens", 0),
                usage.get("completion_tokens", 0)
            )
        logger.info(f"Translation: {artifact.translation[:100]}...")
        
        # Review loop
        workflow_status = WorkflowStatus.MAX_REVISIONS_REACHED
        
        while artifact.revision_number <= self.max_revisions:
            # Review current translation
            logger.info(f"\n[REVIEWER AGENT] Reviewing translation...")
            review, usage = self.reviewer.review(artifact)
            metrics.increment_llm_call()
            if usage:
                metrics.add_token_usage(
                    usage.get("prompt_tokens", 0),
                    usage.get("completion_tokens", 0)
                )
            
            # Update artifact with review
            artifact.update_from_review(review)
            
            logger.info(f"Review status: {review.status}")
            logger.info(f"Review score: {review.score}/10")
            
            if review.status == ReviewStatus.APPROVED:
                logger.info("✓ Translation APPROVED")
                workflow_status = WorkflowStatus.APPROVED
                break
            
            # Needs revision
            logger.info(f"✗ Revision needed (attempt {artifact.revision_number + 1}/{self.max_revisions})")
            if review.feedback:
                logger.info("Feedback:")
                for fb in review.feedback:
                    logger.info(f"  - {fb}")
            
            # Check if we can do another revision
            if artifact.revision_number >= self.max_revisions:
                logger.warning(f"⚠ Maximum revisions ({self.max_revisions}) reached")
                workflow_status = WorkflowStatus.MAX_REVISIONS_REACHED
                break
            
            # Handoff: Send artifact back to Translator with feedback
            logger.info(f"\n[HANDOFF] Sending feedback to Translator Agent...")
            artifact, usage = self.translator.translate(artifact)
            metrics.increment_llm_call()
            if usage:
                metrics.add_token_usage(
                    usage.get("prompt_tokens", 0),
                    usage.get("completion_tokens", 0)
                )
            metrics.revision_count = artifact.revision_number
            logger.info(f"Revised translation: {artifact.translation[:100]}...")
        
        # Finalize metrics
        metrics.end()
        metrics.final_score = artifact.review_score
        metrics.revision_count = artifact.revision_number
        
        logger.info("\n" + "=" * 60)
        logger.info(f"WORKFLOW COMPLETED: {workflow_status}")
        logger.info(f"Final score: {artifact.review_score}/10")
        logger.info(f"Revisions: {artifact.revision_number}")
        logger.info(f"LLM calls: {metrics.llm_call_count}")
        logger.info(f"Execution time: {metrics.execution_time_seconds:.2f}s")
        logger.info("=" * 60)
        
        return artifact, workflow_status, metrics


def multi_agent_translation(
    original_text: str,
    source_language: str = "English",
    target_language: str = "Hindi",
    provider: Optional[GeminiProvider] = None
) -> tuple[TranslationArtifact, WorkflowStatus, WorkflowMetrics]:
    """
    Convenience function for multi-agent translation.
    
    Args:
        original_text: Text to translate.
        source_language: Source language name.
        target_language: Target language name.
        provider: Optional GeminiProvider. If None, creates new one.
    
    Returns:
        Tuple of (artifact, status, metrics)
    """
    if provider is None:
        provider = GeminiProvider()
    
    workflow = TranslationWorkflow(provider)
    return workflow.execute(original_text, source_language, target_language)
