"""Reviewer Agent implementation."""

import logging
import json
from providers.gemini import GeminiProvider
from models.artifacts import TranslationArtifact, ReviewResponse, ReviewStatus

logger = logging.getLogger(__name__)


class ReviewerAgent:
    """
    Agent responsible for reviewing translations.
    
    Responsibilities:
    - Evaluate translation quality
    - Check semantic correctness
    - Check completeness and fluency
    - Provide actionable feedback
    - Decide APPROVED or NEEDS_REVISION
    
    NOT responsible for:
    - Rewriting the translation directly
    """
    
    def __init__(self, provider: GeminiProvider):
        """
        Initialize Reviewer Agent.
        
        Args:
            provider: Gemini provider for LLM calls.
        """
        self.provider = provider
        logger.info("Reviewer Agent initialized")
    
    def review(self, artifact: TranslationArtifact) -> tuple[ReviewResponse, dict]:
        """
        Review the translation in the artifact.
        
        Args:
            artifact: Shared translation artifact with translation to review.
        
        Returns:
            Tuple of (review_response, usage_metadata)
        """
        logger.info("Reviewing translation")
        
        if not artifact.translation:
            raise ValueError("Cannot review artifact without translation")
        
        prompt = f"""You are an expert translation reviewer.

Review the following translation for quality, correctness, and fluency.

Original text ({artifact.source_language}):
{artifact.original_text}

Translation ({artifact.target_language}):
{artifact.translation}

Evaluate the translation on these criteria:
1. Semantic correctness - Does it accurately convey the original meaning?
2. Completeness - Is all information translated without omissions?
3. Fluency - Is it natural and idiomatic in the target language?
4. Grammar - Is it grammatically correct?

Provide your review as JSON with this exact structure:
{{
  "status": "APPROVED" or "NEEDS_REVISION",
  "score": <integer from 0-10>,
  "feedback": [<list of specific, actionable feedback items if revision needed>]
}}

Guidelines:
- Score 0-10 where 10 is perfect
- Use APPROVED if score >= 8 and no significant issues
- Use NEEDS_REVISION if score < 8 or there are correctness issues
- Feedback should be specific and actionable
- Empty feedback list if APPROVED

Respond ONLY with the JSON object, no additional text."""
        
        json_response, usage = self.provider.generate_json(
            prompt,
            temperature=0.3  # Lower temperature for consistent evaluation
        )
        
        try:
            # Parse JSON response
            review_data = json.loads(json_response)
            
            # Create ReviewResponse
            review = ReviewResponse(
                status=ReviewStatus(review_data["status"]),
                score=review_data["score"],
                feedback=review_data.get("feedback", [])
            )
            
            logger.info(
                f"Review completed: {review.status}, "
                f"score={review.score}, "
                f"feedback_items={len(review.feedback)}"
            )
            
            return review, usage
            
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error(f"Failed to parse review response: {e}")
            logger.error(f"Raw response: {json_response}")
            
            # Fallback: return a needs_revision response
            logger.warning("Using fallback review response")
            return ReviewResponse(
                status=ReviewStatus.NEEDS_REVISION,
                score=5,
                feedback=["Error parsing review response - manual review recommended"]
            ), usage
