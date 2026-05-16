from mcp.server.fastmcp import FastMCP
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from app.core.database import SessionLocal
from app.models.persistence import MemoryFragmentModel, CognitiveStateModel
from app.schemas.cognitive import CognitiveState, CognitiveDelta, PersonaAudit
from app.schemas.models import MemoryFragment, Recommendation

mcp = FastMCP("AurenMemory")

@mcp.tool()
def get_optimized_state() -> CognitiveState:
    db = SessionLocal()
    try:
        state = db.query(CognitiveStateModel).filter(CognitiveStateModel.id == 1).first()
        if not state:
            return CognitiveState(id=1, m=[0.5, 0.5, 0.2], narrative="Initial state.")
        return CognitiveState.model_validate(state.__dict__)
    finally:
        db.close()

@mcp.tool()
def evolve_state(delta: CognitiveDelta, audit: Optional[PersonaAudit] = None, recs: Optional[List[Recommendation]] = None):
    db = SessionLocal()
    try:
        state_record = db.query(CognitiveStateModel).filter(CognitiveStateModel.id == 1).first()
        if not state_record:
            state_record = CognitiveStateModel(id=1, m=[0.5, 0.5, 0.2], p={}, narrative="Initial state.")
            db.add(state_record)
            db.commit()
            db.refresh(state_record)

        m = list(state_record.m)
        if delta.mood_shift:
            for i in range(len(delta.mood_shift)):
                if i < 3:
                    m[i] = (m[i] * 0.3) + (delta.mood_shift[i] * 0.7)
            state_record.m = m
        
        if delta.pattern_weights:
            p = dict(state_record.p or {})
            for topic, weight in delta.pattern_weights.items():
                p[topic] = (p.get(topic, 0) + weight) / 2
            state_record.p = p
            
        if audit:
            state_record.cached_audit = audit.model_dump()
        if recs:
            state_record.cached_recommendations = [r.model_dump() for r in recs]

        db.commit()
    finally:
        db.close()

@mcp.tool()
def get_cached_audit() -> Optional[Dict[str, Any]]:
    db = SessionLocal()
    try:
        state = db.query(CognitiveStateModel).filter(CognitiveStateModel.id == 1).first()
        return state.cached_audit if state else None
    finally:
        db.close()

@mcp.tool()
def get_cached_recommendations() -> Optional[List[Dict[str, Any]]]:
    db = SessionLocal()
    try:
        state = db.query(CognitiveStateModel).filter(CognitiveStateModel.id == 1).first()
        return state.cached_recommendations if state else None
    finally:
        db.close()

@mcp.tool()
def list_memories() -> List[MemoryFragment]:
    db = SessionLocal()
    try:
        fragments = db.query(MemoryFragmentModel).order_by(MemoryFragmentModel.created_at.desc()).limit(50).all()
        results = []
        for f in fragments:
            d = f.__dict__.copy()
            # Map DB metadata_json to Schema metadata
            d["metadata"] = d.pop("metadata_json") or {}
            results.append(MemoryFragment.model_validate(d))
        return results
    finally:
        db.close()

@mcp.tool()
def update_memory_fragment(content: str, kind: str, metadata: dict = None):
    db = SessionLocal()
    try:
        fragment = MemoryFragmentModel(
            id=str(uuid.uuid4()),
            content=content,
            kind=kind,
            metadata_json=metadata
        )
        db.add(fragment)
        db.commit()
    finally:
        db.close()
