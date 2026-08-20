"""Data models for translation artifacts and review responses."""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class ReviewStatus(str, Enum):
    """Status of translation review."""
    APPROVED = "APPROVED"
    NEEDS_REVISION = "NEEDS_REVISION"


class WorkflowStatus(str, Enum):
    """Final status of translation workflow."""
    APPROVED = "APPROVED"
    MAX_REVISIONS_REACHED = "MAX_REVISIONS_REACHED"


class ReviewResponse(BaseModel):
    """Response from ReviewerAgent containing evaluation results."""
    
    status: ReviewStatus = Field(
        description="Whether translation is approved or needs revision"
    )
    score: int = Field(
        ge=0,
        le=10,
        description="Quality score from 0-10"
    )
    feedback: list[str] = Field(
        default_factory=list,
        description="List of actionable feedback items for revision"
    )
    
    model_config = ConfigDict(use_enum_values=True)


class TranslationArtifact(BaseModel):
    """Shared artifact passed between Translator and Reviewer agents."""
    
    original_text: str = Field(
        description="Original text to translate"
    )
    source_language: str = Field(
        description="Source language (e.g., 'English')"
    )
    target_language: str = Field(
        description="Target language (e.g., 'Hindi')"
    )
    translation: Optional[str] = Field(
        default=None,
        description="Current translation (None if not yet translated)"
    )
    revision_number: int = Field(
        default=0,
        description="Number of revisions performed"
    )
    review_status: Optional[ReviewStatus] = Field(
        default=None,
        description="Current review status"
    )
    review_feedback: list[str] = Field(
        default_factory=list,
        description="Feedback from reviewer for revision"
    )
    review_score: Optional[int] = Field(
        default=None,
        ge=0,
        le=10,
        description="Latest review score"
    )
    
    model_config = ConfigDict(use_enum_values=True)
    
    def update_from_review(self, review: ReviewResponse) -> None:
        """Update artifact with review results."""
        self.review_status = review.status
        self.review_score = review.score
        self.review_feedback = review.feedback
    
    def increment_revision(self) -> None:
        """Increment revision counter."""
        self.revision_number += 1
