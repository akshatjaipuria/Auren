from __future__ import annotations
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class JournalBase(BaseModel):
    content: str
    location: Optional[Dict[str, float]] = None # {"lat": 0.0, "lon": 0.0}

class JournalCreate(JournalBase):
    pass

class Journal(JournalBase):
    id: str
    created_at: datetime
    mood_score: Optional[float] = None
    topics: List[str] = []
    sentiment: Optional[str] = None
    embedding: Optional[List[float]] = None

    class Config:
        from_attributes = True

class CognitiveInsight(BaseModel):
    mood_score: float = Field(..., ge=-1, le=1)
    sentiment: str
    topics: List[str]
    behavioral_signals: List[str] = []
    suggested_memory_updates: List[str] = []

class MemoryFragment(BaseModel):
    id: str
    kind: str # "pattern", "summary", "preference"
    content: str
    strength: float = 1.0
    evidence_ids: List[str] = [] # References to journals
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = {}

class Recommendation(BaseModel):
    id: str
    activity_name: str
    reasoning: str
    category: str # "activity", "reflection", "rest"
    context_match_score: float
    is_time_sensitive: bool = False
    metadata: Dict[str, Any] = {}

class UserContext(BaseModel):
    time_of_day: str
    weather: Optional[str] = None
    recent_mood_avg: float
    active_patterns: List[str]
