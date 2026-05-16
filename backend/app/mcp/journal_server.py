from __future__ import annotations
import uuid
from datetime import datetime
from typing import List, Optional, Dict
from mcp.server.fastmcp import FastMCP
from app.schemas.models import Journal, JournalCreate, CognitiveInsight
from app.core.database import SessionLocal, engine, Base
from app.models.persistence import JournalModel
from app.core.logger import mcp_logger

# Ensure tables are created
Base.metadata.create_all(bind=engine)

mcp = FastMCP("AurenJournalServer")

@mcp.tool()
def add_journal(content: str, location: Optional[Dict[str, float]] = None) -> str:
    """
    Adds a new journal entry to the user's history in the DB.
    """
    mcp_logger.info("Journal: Saving new entry to database.")
    db = SessionLocal()
    try:
        journal_id = str(uuid.uuid4())
        db_entry = JournalModel(
            id=journal_id,
            content=content,
            location=location,
            created_at=datetime.utcnow(),
            topics=[]
        )
        db.add(db_entry)
        db.commit()
        return journal_id
    finally:
        db.close()

@mcp.tool()
def list_journals(limit: int = 10) -> List[Journal]:
    """
    Retrieves the most recent journal entries from the DB.
    """
    db = SessionLocal()
    try:
        entries = db.query(JournalModel).order_by(JournalModel.created_at.desc()).limit(limit).all()
        return [Journal.model_validate(e.__dict__) for e in entries]
    finally:
        db.close()

@mcp.tool()
def update_journal_insight(journal_id: str, insight: CognitiveInsight):
    """
    Updates a journal entry with behavioral insights from the analysis agent.
    """
    db = SessionLocal()
    try:
        entry = db.query(JournalModel).filter(JournalModel.id == journal_id).first()
        if entry:
            entry.mood_score = insight.mood_score
            entry.sentiment = insight.sentiment
            entry.topics = insight.topics
            db.commit()
    finally:
        db.close()

@mcp.tool()
def get_journal_by_id(journal_id: str) -> Optional[Journal]:
    """
    Retrieves a specific journal entry by its unique ID from the DB.
    """
    db = SessionLocal()
    try:
        entry = db.query(JournalModel).filter(JournalModel.id == journal_id).first()
        return Journal.model_validate(entry.__dict__) if entry else None
    finally:
        db.close()

@mcp.tool()
def delete_journal(journal_id: str) -> str:
    """
    Deletes a journal entry from the DB by its ID.
    """
    db = SessionLocal()
    try:
        entry = db.query(JournalModel).filter(JournalModel.id == journal_id).first()
        if entry:
            db.delete(entry)
            db.commit()
            return f"Journal {journal_id} successfully deleted."
        return "Journal not found."
    finally:
        db.close()

if __name__ == "__main__":
    mcp.run()
