from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class JournalModel(Base):
    __tablename__ = "journals"
    id = Column(String, primary_key=True)
    content = Column(String)
    location = Column(JSON, nullable=True) # Changed to JSON to match Dict[str, float]
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Behavioral Metadata
    mood_score = Column(Float, nullable=True)
    sentiment = Column(String, nullable=True)
    topics = Column(JSON, default=[])

class MemoryFragmentModel(Base):
    __tablename__ = "memories"
    id = Column(Integer, primary_key=True)
    content = Column(String)
    kind = Column(String) # "fragment", "pattern", "archetype"
    strength = Column(Float, default=1.0)
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class CognitiveStateModel(Base):
    __tablename__ = "cognitive_state"
    id = Column(Integer, primary_key=True)
    m = Column(JSON) # Vector [stability, energy, entropy]
    p = Column(JSON) # Pattern weights
    narrative = Column(String)
    
    # Caching for LLM reduction
    cached_audit = Column(JSON, nullable=True)
    cached_recommendations = Column(JSON, nullable=True)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class InterventionModel(Base):
    __tablename__ = "interventions"
    id = Column(Integer, primary_key=True)
    activity_name = Column(String)
    category = Column(String)
    impact_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
