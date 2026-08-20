"""Translator Agent implementation."""

import logging
from providers.gemini import GeminiProvider
from models.artifacts import TranslationArtifact

logger = logging.getLogger(__name__)


class TranslatorAgent:
    """
    Agent responsible for creating and revising translations.
    
    Responsibilities:
    - Create initial translation
    - Revise translation based on reviewer feedback
    - Update shared artifact
    
    NOT responsible for:
    - Approving translations (Reviewer's job)
    - Final quality decisions
    """
    
    def __init__(self, provider: GeminiProvider):
        """
        Initialize Translator Agent.
        
        Args:
            provider: Gemini provider for LLM calls.
        """
        self.provider = provider
        logger.info("Translator Agent initialized")
    
    def translate(self, artifact: TranslationArtifact) -> tuple[TranslationArtifact, dict]:
        """
        Translate or revise the text in the artifact.
        
        Args:
            artifact: Shared translation artifact.
        
        Returns:
            Tuple of (updated_artifact, usage_metadata)
        """
        if artifact.translation is None:
            # Initial translation
            return self._create_initial_translation(artifact)
        else:
            # Revision based on feedback
            return self._revise_translation(artifact)
    
    def _create_initial_translation(
        self,
        artifact: TranslationArtifact
    ) -> tuple[TranslationArtifact, dict]:
        """Create the initial translation."""
        logger.info(
            f"Creating initial translation: {artifact.source_language} → "
            f"{artifact.target_language}"
        )
        
        prompt = f"""You are an expert translator.

Translate the following text from {artifact.source_language} to {artifact.target_language}.

Requirements:
- Maintain the original meaning precisely
- Use natural, fluent language in the target language
- Preserve the tone and style
- Do not add or omit information

Text to translate:
{artifact.original_text}

Provide ONLY the translation, no explanations or additional text."""
        
        translation, usage = self.provider.generate_text(
            prompt,
            temperature=0.3  # Lower temperature for more consistent translations
        )
        
        artifact.translation = translation.strip()
        artifact.revision_number = 0
        
        logger.info(f"Initial translation created: {len(translation)} chars")
        
        return artifact, usage
    
    def _revise_translation(
        self,
        artifact: TranslationArtifact
    ) -> tuple[TranslationArtifact, dict]:
        """Revise translation based on reviewer feedback."""
        logger.info(f"Revising translation (revision #{artifact.revision_number + 1})")
        
        feedback_text = "\n".join(f"- {fb}" for fb in artifact.review_feedback)
        
        prompt = f"""You are an expert translator. You previously translated text, but it needs revision.

Original text ({artifact.source_language}):
{artifact.original_text}

Your previous translation ({artifact.target_language}):
{artifact.translation}

Reviewer feedback:
{feedback_text}

Please revise the translation addressing all the feedback points.

Requirements:
- Maintain the original meaning precisely
- Use natural, fluent language
- Address each feedback point
- Improve quality based on the critique

Provide ONLY the revised translation, no explanations."""
        
        revised_translation, usage = self.provider.generate_text(
            prompt,
            temperature=0.3
        )
        
        artifact.translation = revised_translation.strip()
        artifact.increment_revision()
        
        logger.info(
            f"Translation revised (revision #{artifact.revision_number}): "
            f"{len(revised_translation)} chars"
        )
        
        return artifact, usage
