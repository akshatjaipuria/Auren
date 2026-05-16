from __future__ import annotations
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field

class CognitiveState(BaseModel):
    m: List[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0])
    p: Dict[str, float] = Field(default_factory=dict)
    t: List[str] = Field(default_factory=list)
    i: Dict[str, float] = Field(default_factory=dict)

class CognitiveDelta(BaseModel):
    """
    Represents a structured update to the cognitive state.
    """
    mood_shift: Optional[List[float]] = None
    pattern_weights: Optional[Dict[str, float]] = None
    new_tags: Optional[List[str]] = None

class PersonaAudit(BaseModel):
    """
    HUMAN-READABLE REPRESENTATION
    Used for frontend visualization (Charts/Text).
    """
    narrative_summary: str
    mood_chart_data: List[Dict[str, Any]]
    active_patterns_description: List[str]
    recommendation_logic: str
