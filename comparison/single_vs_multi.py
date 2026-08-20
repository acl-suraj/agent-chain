"""Comparison between single-agent and multi-agent approaches."""

import logging
from typing import Optional

from providers.gemini import GeminiProvider
from models.metrics import WorkflowMetrics
from workflow.translation_chain import multi_agent_translation

logger = logging.getLogger(__name__)


class SingleAgentTranslation:
    """Single-agent baseline for translation."""
    
    def __init__(self, provider: GeminiProvider):
        """
        Initialize single-agent translator.
        
        Args:
            provider: Gemini provider for LLM calls.
        """
        self.provider = provider
    
    def translate(
        self,
        original_text: str,
        source_language: str,
        target_language: str
    ) -> tuple[str, int, WorkflowMetrics]:
        """
        Translate using single LLM call with self-review.
        
        Args:
            original_text: Text to translate.
            source_language: Source language name.
            target_language: Target language name.
        
        Returns:
            Tuple of (translation, self_review_score, metrics)
        """
        logger.info("=" * 60)
        logger.info("SINGLE-AGENT APPROACH STARTED")
        logger.info(f"Translation: {source_language} → {target_language}")
        logger.info("=" * 60)
        
        metrics = WorkflowMetrics()
        metrics.start()
        
        prompt = f"""You are an expert translator and reviewer.

Translate the following text from {source_language} to {target_language}, then evaluate your own translation.

Original text:
{original_text}

Instructions:
1. First, provide the translation
2. Then, evaluate your translation on a scale of 0-10
3. Format your response as:

TRANSLATION:
[your translation here]

SELF-REVIEW SCORE: [0-10]

Be critical in your self-evaluation. Consider:
- Semantic accuracy
- Completeness
- Fluency and naturalness
- Grammar"""
        
        logger.info("\n[SINGLE AGENT] Translating and self-reviewing...")
        response, usage = self.provider.generate_text(
            prompt,
            temperature=0.3
        )
        
        metrics.increment_llm_call()
        if usage:
            metrics.add_token_usage(
                usage.get("prompt_tokens", 0),
                usage.get("completion_tokens", 0)
            )
        
        # Parse response
        translation, score = self._parse_response(response)
        
        metrics.end()
        metrics.final_score = score
        
        logger.info(f"\nTranslation: {translation[:100]}...")
        logger.info(f"Self-review score: {score}/10")
        logger.info(f"LLM calls: {metrics.llm_call_count}")
        logger.info(f"Execution time: {metrics.execution_time_seconds:.2f}s")
        logger.info("=" * 60)
        
        return translation, score, metrics
    
    def _parse_response(self, response: str) -> tuple[str, int]:
        """
        Parse single-agent response to extract translation and score.
        
        Args:
            response: Raw LLM response.
        
        Returns:
            Tuple of (translation, score)
        """
        lines = response.strip().split('\n')
        translation = ""
        score = 8  # Default fallback
        
        in_translation = False
        for line in lines:
            line_upper = line.upper().strip()
            
            if "TRANSLATION:" in line_upper:
                in_translation = True
                # Check if translation is on same line
                if ":" in line:
                    trans_text = line.split(":", 1)[1].strip()
                    if trans_text:
                        translation = trans_text
                continue
            
            if "SELF-REVIEW SCORE:" in line_upper or "SCORE:" in line_upper:
                in_translation = False
                # Extract score
                for word in line.split():
                    if word.isdigit():
                        score = int(word)
                        break
                continue
            
            if in_translation and line.strip():
                if translation:
                    translation += " " + line.strip()
                else:
                    translation = line.strip()
        
        return translation, score


def compare_approaches(
    original_text: str,
    source_language: str = "English",
    target_language: str = "Hindi",
    provider: Optional[GeminiProvider] = None
) -> dict:
    """
    Compare single-agent vs multi-agent approaches.
    
    Args:
        original_text: Text to translate.
        source_language: Source language name.
        target_language: Target language name.
        provider: Optional GeminiProvider. If None, creates new one.
    
    Returns:
        Dictionary with comparison results.
    """
    if provider is None:
        provider = GeminiProvider()
    
    # Single-agent approach
    single_agent = SingleAgentTranslation(provider)
    single_translation, single_score, single_metrics = single_agent.translate(
        original_text,
        source_language,
        target_language
    )
    
    print("\n" + "=" * 80 + "\n")
    
    # Multi-agent approach
    artifact, status, multi_metrics = multi_agent_translation(
        original_text,
        source_language,
        target_language,
        provider
    )
    
    # Compile comparison
    comparison = {
        "original_text": original_text,
        "source_language": source_language,
        "target_language": target_language,
        "single_agent": {
            "translation": single_translation,
            "score": single_score,
            "metrics": single_metrics.to_dict()
        },
        "multi_agent": {
            "translation": artifact.translation,
            "score": artifact.review_score,
            "status": status,
            "revisions": artifact.revision_number,
            "metrics": multi_metrics.to_dict()
        }
    }
    
    return comparison
