# Recommendation Server Implementation
from __future__ import annotations
from mcp.server.fastmcp import FastMCP
from app.core.database import SessionLocal, engine, Base
from app.models.persistence import InterventionModel
from datetime import datetime

# Ensure tables are created
Base.metadata.create_all(bind=engine)

mcp = FastMCP("AurenRecommendationServer")

@mcp.tool()
def record_intervention(activity: str, reason: str, context: dict):
    """
    Logs a suggested activity to the database.
    """
    db = SessionLocal()
    try:
        new_entry = InterventionModel(
            activity=activity,
            reason=reason,
            context=context,
            status="suggested",
            created_at=datetime.utcnow()
        )
        db.add(new_entry)
        db.commit()
        return "Intervention recorded in DB."
    finally:
        db.close()

@mcp.tool()
def get_intervention_history(limit: int = 5):
    """
    Returns the most recent suggested interventions from the DB.
    """
    db = SessionLocal()
    try:
        entries = db.query(InterventionModel).order_by(InterventionModel.created_at.desc()).limit(limit).all()
        return [
            {
                "activity": e.activity,
                "reason": e.reason,
                "context": e.context,
                "status": e.status,
                "created_at": e.created_at.isoformat()
            } for e in entries
        ]
    finally:
        db.close()

if __name__ == "__main__":
    mcp.run()
