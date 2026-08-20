"""Tests for Translator and Reviewer agents."""

import pytest
from unittest.mock import Mock
from agents.translator import TranslatorAgent
from agents.reviewer import ReviewerAgent
from models.artifacts import (
    TranslationArtifact,
    ReviewResponse,
    ReviewStatus
)


class TestTranslatorAgent:
    """Test TranslatorAgent."""
    
    def test_initial_translation(self):
        """Test creating initial translation."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.return_value = (
            "यह एक परीक्षण है",
            {"prompt_tokens": 50, "completion_tokens": 20}
        )
        
        # Create agent
        agent = TranslatorAgent(mock_provider)
        
        # Create artifact without translation
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi"
        )
        
        # Translate
        updated_artifact, usage = agent.translate(artifact)
        
        # Verify
        assert updated_artifact.translation == "यह एक परीक्षण है"
        assert updated_artifact.revision_number == 0
        assert mock_provider.generate_text.called
        assert usage["prompt_tokens"] == 50
    
    def test_revision_with_feedback(self):
        """Test revising translation based on feedback."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.return_value = (
            "यह एक बेहतर अनुवाद है",
            {"prompt_tokens": 80, "completion_tokens": 25}
        )
        
        # Create agent
        agent = TranslatorAgent(mock_provider)
        
        # Create artifact with existing translation and feedback
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi",
            translation="यह एक परीक्षण है",
            revision_number=0,
            review_feedback=["Make it more natural", "Improve fluency"]
        )
        
        # Revise
        updated_artifact, usage = agent.translate(artifact)
        
        # Verify
        assert updated_artifact.translation == "यह एक बेहतर अनुवाद है"
        assert updated_artifact.revision_number == 1
        assert mock_provider.generate_text.called
        
        # Check that prompt includes feedback
        call_args = mock_provider.generate_text.call_args
        prompt = call_args[0][0]
        assert "Make it more natural" in prompt
        assert "Improve fluency" in prompt


class TestReviewerAgent:
    """Test ReviewerAgent."""
    
    def test_approved_review(self):
        """Test reviewing and approving a good translation."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_json.return_value = (
            '{"status": "APPROVED", "score": 9, "feedback": []}',
            {"prompt_tokens": 60, "completion_tokens": 15}
        )
        
        # Create agent
        agent = ReviewerAgent(mock_provider)
        
        # Create artifact with translation
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi",
            translation="यह एक परीक्षण है"
        )
        
        # Review
        review, usage = agent.review(artifact)
        
        # Verify
        assert review.status == ReviewStatus.APPROVED
        assert review.score == 9
        assert review.feedback == []
        assert mock_provider.generate_json.called
    
    def test_needs_revision_review(self):
        """Test reviewing and requesting revision."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_json.return_value = (
            '{"status": "NEEDS_REVISION", "score": 6, '
            '"feedback": ["Improve fluency", "Fix grammar"]}',
            {"prompt_tokens": 60, "completion_tokens": 20}
        )
        
        # Create agent
        agent = ReviewerAgent(mock_provider)
        
        # Create artifact with translation
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi",
            translation="यह एक परीक्षण है"
        )
        
        # Review
        review, usage = agent.review(artifact)
        
        # Verify
        assert review.status == ReviewStatus.NEEDS_REVISION
        assert review.score == 6
        assert len(review.feedback) == 2
        assert "Improve fluency" in review.feedback
        assert "Fix grammar" in review.feedback
    
    def test_review_without_translation_raises_error(self):
        """Test that reviewing without translation raises error."""
        mock_provider = Mock()
        agent = ReviewerAgent(mock_provider)
        
        # Artifact without translation
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi"
        )
        
        # Should raise error
        with pytest.raises(ValueError, match="Cannot review artifact without translation"):
            agent.review(artifact)
    
    def test_invalid_json_fallback(self):
        """Test that invalid JSON response uses fallback."""
        # Mock provider returning invalid JSON
        mock_provider = Mock()
        mock_provider.generate_json.return_value = (
            'This is not valid JSON',
            {"prompt_tokens": 60, "completion_tokens": 10}
        )
        
        # Create agent
        agent = ReviewerAgent(mock_provider)
        
        # Create artifact
        artifact = TranslationArtifact(
            original_text="This is a test",
            source_language="English",
            target_language="Hindi",
            translation="यह एक परीक्षण है"
        )
        
        # Review (should not raise, uses fallback)
        review, usage = agent.review(artifact)
        
        # Verify fallback response
        assert review.status == ReviewStatus.NEEDS_REVISION
        assert review.score == 5
        assert len(review.feedback) > 0
