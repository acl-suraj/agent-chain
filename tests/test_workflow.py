"""Tests for multi-agent translation workflow."""

import pytest
from unittest.mock import Mock
from workflow.translation_chain import TranslationWorkflow
from models.artifacts import ReviewStatus, WorkflowStatus


class TestTranslationWorkflow:
    """Test TranslationWorkflow orchestration."""
    
    def test_immediate_approval(self):
        """
        Scenario 1: Translator → Reviewer → APPROVED
        
        Translation is approved on first review.
        """
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.side_effect = [
            # Initial translation
            ("यह एक परीक्षण है", {"prompt_tokens": 50, "completion_tokens": 20}),
        ]
        mock_provider.generate_json.side_effect = [
            # First review: APPROVED
            ('{"status": "APPROVED", "score": 9, "feedback": []}',
             {"prompt_tokens": 60, "completion_tokens": 15}),
        ]
        
        # Create workflow
        workflow = TranslationWorkflow(mock_provider, max_revisions=3)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "This is a test",
            "English",
            "Hindi"
        )
        
        # Verify
        assert status == WorkflowStatus.APPROVED
        assert artifact.translation is not None
        assert artifact.revision_number == 0
        assert artifact.review_status == ReviewStatus.APPROVED
        assert artifact.review_score == 9
        assert metrics.llm_call_count == 2  # 1 translate + 1 review
        assert metrics.revision_count == 0
    
    def test_one_revision_then_approval(self):
        """
        Scenario 2: Translator → Reviewer → NEEDS_REVISION
                   → Translator → Reviewer → APPROVED
        
        Translation needs one revision, then is approved.
        """
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.side_effect = [
            # Initial translation
            ("यह एक परीक्षण है", {"prompt_tokens": 50, "completion_tokens": 20}),
            # Revised translation
            ("यह एक बेहतर परीक्षण है", {"prompt_tokens": 80, "completion_tokens": 25}),
        ]
        mock_provider.generate_json.side_effect = [
            # First review: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 6, '
             '"feedback": ["Improve fluency", "Use more natural expression"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Second review: APPROVED
            ('{"status": "APPROVED", "score": 9, "feedback": []}',
             {"prompt_tokens": 60, "completion_tokens": 15}),
        ]
        
        # Create workflow
        workflow = TranslationWorkflow(mock_provider, max_revisions=3)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "This is a test",
            "English",
            "Hindi"
        )
        
        # Verify
        assert status == WorkflowStatus.APPROVED
        assert artifact.translation == "यह एक बेहतर परीक्षण है"
        assert artifact.revision_number == 1
        assert artifact.review_status == ReviewStatus.APPROVED
        assert artifact.review_score == 9
        assert metrics.llm_call_count == 4  # 1 translate + 1 review + 1 revise + 1 review
        assert metrics.revision_count == 1
    
    def test_max_revisions_reached(self):
        """
        Scenario 3: Translator → Reviewer → NEEDS_REVISION
                   → NEEDS_REVISION → NEEDS_REVISION
                   → MAX_REVISIONS_REACHED
        
        Translation continues to need revision until max is reached.
        """
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.side_effect = [
            # Initial translation
            ("यह एक परीक्षण है", {"prompt_tokens": 50, "completion_tokens": 20}),
            # Revision 1
            ("यह एक बेहतर परीक्षण है", {"prompt_tokens": 80, "completion_tokens": 25}),
            # Revision 2
            ("यह एक और बेहतर परीक्षण है", {"prompt_tokens": 80, "completion_tokens": 25}),
            # Revision 3
            ("यह सबसे अच्छा परीक्षण है", {"prompt_tokens": 80, "completion_tokens": 25}),
        ]
        mock_provider.generate_json.side_effect = [
            # Review 1: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 5, "feedback": ["Improve"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Review 2: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 6, "feedback": ["Still improve"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Review 3: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 6, "feedback": ["Still needs work"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Review 4: NEEDS_REVISION (after max revisions)
            ('{"status": "NEEDS_REVISION", "score": 7, "feedback": ["Better but not perfect"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
        ]
        
        # Create workflow with max_revisions=3
        workflow = TranslationWorkflow(mock_provider, max_revisions=3)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "This is a test",
            "English",
            "Hindi"
        )
        
        # Verify
        assert status == WorkflowStatus.MAX_REVISIONS_REACHED
        assert artifact.translation is not None
        assert artifact.revision_number == 3
        assert artifact.review_status == ReviewStatus.NEEDS_REVISION
        # Total calls: 1 initial + 3 revisions + 4 reviews = 8
        assert metrics.llm_call_count == 8
        assert metrics.revision_count == 3
    
    def test_two_revisions_then_approval(self):
        """Test workflow with two revisions before approval."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.side_effect = [
            # Initial translation
            ("Translation 1", {"prompt_tokens": 50, "completion_tokens": 20}),
            # Revision 1
            ("Translation 2", {"prompt_tokens": 80, "completion_tokens": 25}),
            # Revision 2
            ("Translation 3", {"prompt_tokens": 80, "completion_tokens": 25}),
        ]
        mock_provider.generate_json.side_effect = [
            # Review 1: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 5, "feedback": ["Issue 1"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Review 2: NEEDS_REVISION
            ('{"status": "NEEDS_REVISION", "score": 7, "feedback": ["Issue 2"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            # Review 3: APPROVED
            ('{"status": "APPROVED", "score": 9, "feedback": []}',
             {"prompt_tokens": 60, "completion_tokens": 15}),
        ]
        
        # Create workflow
        workflow = TranslationWorkflow(mock_provider, max_revisions=3)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "Test text",
            "English",
            "Hindi"
        )
        
        # Verify
        assert status == WorkflowStatus.APPROVED
        assert artifact.revision_number == 2
        assert metrics.llm_call_count == 6  # 3 translates + 3 reviews
        assert metrics.revision_count == 2
    
    def test_custom_max_revisions(self):
        """Test workflow with custom max_revisions setting."""
        # Mock provider - always needs revision
        mock_provider = Mock()
        mock_provider.generate_text.side_effect = [
            ("Translation 1", {"prompt_tokens": 50, "completion_tokens": 20}),
            ("Translation 2", {"prompt_tokens": 80, "completion_tokens": 25}),
        ]
        mock_provider.generate_json.side_effect = [
            ('{"status": "NEEDS_REVISION", "score": 5, "feedback": ["Issue"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
            ('{"status": "NEEDS_REVISION", "score": 6, "feedback": ["Issue"]}',
             {"prompt_tokens": 60, "completion_tokens": 20}),
        ]
        
        # Create workflow with max_revisions=1
        workflow = TranslationWorkflow(mock_provider, max_revisions=1)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "Test text",
            "English",
            "Hindi"
        )
        
        # Verify - should stop after 1 revision
        assert status == WorkflowStatus.MAX_REVISIONS_REACHED
        assert artifact.revision_number == 1
        assert metrics.revision_count == 1
    
    def test_metrics_collection(self):
        """Test that metrics are properly collected."""
        # Mock provider
        mock_provider = Mock()
        mock_provider.generate_text.return_value = (
            "Translation",
            {"prompt_tokens": 50, "completion_tokens": 20}
        )
        mock_provider.generate_json.return_value = (
            '{"status": "APPROVED", "score": 9, "feedback": []}',
            {"prompt_tokens": 60, "completion_tokens": 15}
        )
        
        # Create workflow
        workflow = TranslationWorkflow(mock_provider)
        
        # Execute
        artifact, status, metrics = workflow.execute(
            "Test",
            "English",
            "Hindi"
        )
        
        # Verify metrics
        assert metrics.llm_call_count == 2
        assert metrics.revision_count == 0
        assert metrics.final_score == 9
        assert metrics.execution_time_seconds is not None
        assert metrics.execution_time_seconds > 0
        assert metrics.token_usage.prompt_tokens == 110  # 50 + 60
        assert metrics.token_usage.completion_tokens == 35  # 20 + 15
        assert metrics.token_usage.total_tokens == 145
