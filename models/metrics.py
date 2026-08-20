"""Metrics collection for workflow comparison."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class UsageMetrics:
    """Token usage metrics from LLM calls."""
    
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    
    def add(self, prompt: int, completion: int) -> None:
        """Add token counts from a single LLM call."""
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens += prompt + completion


@dataclass
class WorkflowMetrics:
    """Metrics collected during workflow execution."""
    
    # Execution tracking
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    execution_time_seconds: Optional[float] = None
    
    # LLM usage
    llm_call_count: int = 0
    token_usage: UsageMetrics = field(default_factory=UsageMetrics)
    
    # Workflow-specific
    revision_count: int = 0
    final_score: Optional[int] = None
    
    # Cost (only if calculable)
    estimated_cost: Optional[float] = None
    cost_note: str = "Cost calculation not available"
    
    def start(self) -> None:
        """Mark workflow start time."""
        self.start_time = datetime.now()
    
    def end(self) -> None:
        """Mark workflow end time and calculate duration."""
        self.end_time = datetime.now()
        if self.start_time:
            self.execution_time_seconds = (
                self.end_time - self.start_time
            ).total_seconds()
    
    def increment_llm_call(self) -> None:
        """Increment LLM call counter."""
        self.llm_call_count += 1
    
    def add_token_usage(
        self,
        prompt_tokens: int,
        completion_tokens: int
    ) -> None:
        """Add token usage from an LLM call."""
        self.token_usage.add(prompt_tokens, completion_tokens)
    
    def to_dict(self) -> dict:
        """Convert metrics to dictionary for display."""
        return {
            "execution_time_seconds": round(self.execution_time_seconds, 3) 
                if self.execution_time_seconds else None,
            "llm_call_count": self.llm_call_count,
            "revision_count": self.revision_count,
            "token_usage": {
                "prompt_tokens": self.token_usage.prompt_tokens,
                "completion_tokens": self.token_usage.completion_tokens,
                "total_tokens": self.token_usage.total_tokens,
            },
            "final_score": self.final_score,
            "estimated_cost": self.estimated_cost,
            "cost_note": self.cost_note if not self.estimated_cost else None,
        }
