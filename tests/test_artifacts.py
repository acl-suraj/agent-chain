"""Tests for translation artifacts and data models."""

import pytest
from models.artifacts import (
    TranslationArtifact,
    ReviewResponse,
    ReviewStatus,
    WorkflowStatus
)


class TestReviewStatus:
    """Test ReviewStatus enum."""
    
    def test_status_values(self):
        """Test that status enum has expected values."""
        assert ReviewStatus.APPROVED == "APPROVED"
        assert ReviewStatus.NEEDS_REVISION == "NEEDS_REVISION"


class TestWorkflowStatus:
    """Test WorkflowStatus enum."""
    
    def test_status_values(self):
        """Test that workflow status enum has expected values."""
        assert WorkflowStatus.APPROVED == "APPROVED"
        assert WorkflowStatus.MAX_REVISIONS_REACHED == "MAX_REVISIONS_REACHED"


class TestReviewResponse:
    """Test ReviewResponse model."""
    
    def test_create_approved_review(self):
        """Test creating an approved review."""
        review = ReviewResponse(
            status=ReviewStatus.APPROVED,
            score=9,
            feedback=[]
        )
        
        assert review.status == ReviewStatus.APPROVED
        assert review.score == 9
        assert review.feedback == []
    
    def test_create_needs_revision_review(self):
        """Test creating a needs-revision review."""
        feedback = ["Improve fluency", "Fix grammar"]
        review = ReviewResponse(
            status=ReviewStatus.NEEDS_REVISION,
            score=6,
            feedback=feedback
        )
        
        assert review.status == ReviewStatus.NEEDS_REVISION
        assert review.score == 6
        assert review.feedback == feedback
    
    def test_score_validation(self):
        """Test that score is validated to be 0-10."""
        # Valid scores
        ReviewResponse(status=ReviewStatus.APPROVED, score=0, feedback=[])
        ReviewResponse(status=ReviewStatus.APPROVED, score=10, feedback=[])
        
        # Invalid scores should raise validation error
        with pytest.raises(Exception):  # Pydantic validation error
            ReviewResponse(status=ReviewStatus.APPROVED, score=-1, feedback=[])
        
        with pytest.raises(Exception):
            ReviewResponse(status=ReviewStatus.APPROVED, score=11, feedback=[])


class TestTranslationArtifact:
    """Test TranslationArtifact model."""
    
    def test_create_empty_artifact(self):
        """Test creating an artifact with no translation."""
        artifact = TranslationArtifact(
            original_text="Hello world",
            source_language="English",
            target_language="Hindi"
        )
        
        assert artifact.original_text == "Hello world"
        assert artifact.source_language == "English"
        assert artifact.target_language == "Hindi"
        assert artifact.translation is None
        assert artifact.revision_number == 0
        assert artifact.review_status is None
        assert artifact.review_feedback == []
        assert artifact.review_score is None
    
    def test_create_artifact_with_translation(self):
        """Test creating an artifact with initial translation."""
        artifact = TranslationArtifact(
            original_text="Hello world",
            source_language="English",
            target_language="Hindi",
            translation="नमस्ते दुनिया"
        )
        
        assert artifact.translation == "नमस्ते दुनिया"
    
    def test_update_from_review_approved(self):
        """Test updating artifact from an approved review."""
        artifact = TranslationArtifact(
            original_text="Hello",
            source_language="English",
            target_language="Hindi",
            translation="नमस्ते"
        )
        
        review = ReviewResponse(
            status=ReviewStatus.APPROVED,
            score=9,
            feedback=[]
        )
        
        artifact.update_from_review(review)
        
        assert artifact.review_status == ReviewStatus.APPROVED
        assert artifact.review_score == 9
        assert artifact.review_feedback == []
    
    def test_update_from_review_needs_revision(self):
        """Test updating artifact from a needs-revision review."""
        artifact = TranslationArtifact(
            original_text="Hello",
            source_language="English",
            target_language="Hindi",
            translation="नमस्ते"
        )
        
        feedback = ["Use more natural greeting", "Consider context"]
        review = ReviewResponse(
            status=ReviewStatus.NEEDS_REVISION,
            score=6,
            feedback=feedback
        )
        
        artifact.update_from_review(review)
        
        assert artifact.review_status == ReviewStatus.NEEDS_REVISION
        assert artifact.review_score == 6
        assert artifact.review_feedback == feedback
    
    def test_increment_revision(self):
        """Test incrementing revision counter."""
        artifact = TranslationArtifact(
            original_text="Hello",
            source_language="English",
            target_language="Hindi"
        )
        
        assert artifact.revision_number == 0
        
        artifact.increment_revision()
        assert artifact.revision_number == 1
        
        artifact.increment_revision()
        assert artifact.revision_number == 2
    
    def test_multiple_review_cycles(self):
        """Test artifact through multiple review cycles."""
        artifact = TranslationArtifact(
            original_text="Hello",
            source_language="English",
            target_language="Hindi",
            translation="नमस्ते"
        )
        
        # First review: needs revision
        review1 = ReviewResponse(
            status=ReviewStatus.NEEDS_REVISION,
            score=5,
            feedback=["Improve tone"]
        )
        artifact.update_from_review(review1)
        artifact.increment_revision()
        
        assert artifact.revision_number == 1
        assert artifact.review_status == ReviewStatus.NEEDS_REVISION
        
        # Second review: approved
        review2 = ReviewResponse(
            status=ReviewStatus.APPROVED,
            score=9,
            feedback=[]
        )
        artifact.update_from_review(review2)
        
        assert artifact.revision_number == 1  # Not incremented on approval
        assert artifact.review_status == ReviewStatus.APPROVED
        assert artifact.review_score == 9
