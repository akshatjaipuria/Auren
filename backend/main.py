import logging
import traceback
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.schemas.models import JournalCreate, Journal, Recommendation, MemoryFragment
from app.schemas.cognitive import PersonaAudit
from app.mcp.journal_server import add_journal, list_journals
from app.mcp.memory_server import list_memories
from app.agents.brain import AurenBrain
from app.core.logger import agent_logger

app = FastAPI(title="Auren API", version="0.1.0")
brain = AurenBrain()

# Global Exception Handler for Diagnosis
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    agent_logger.error(f"UNHANDLED EXCEPTION: {str(exc)}")
    agent_logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"message": "An internal error occurred in the Auren Brain.", "detail": str(exc)},
    )

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/journals", response_model=dict)
async def create_journal_entry(entry: JournalCreate):
    """
    Submits a new journal entry and triggers the analysis pipeline.
    """
    try:
        # 1. Save to Journal MCP
        journal_id = add_journal(entry.content, entry.location)
        
        # 2. Trigger Brain processing (Analysis + Memory Update)
        # For the MVP, we wait for this to complete.
        insight = await brain.process_new_journal(journal_id)
        
        return {"status": "success", "id": journal_id, "insight": insight}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/recommendations", response_model=list[Recommendation])
async def get_recommendations():
    """
    Returns contextual suggestions based on current state and history.
    """
    return await brain.get_daily_suggestions()

@app.get("/api/journals", response_model=list[Journal])
async def get_journal_history():
    """
    Returns the historical list of journals for the UI Archive.
    """
    return list_journals(limit=20)

@app.delete("/api/journals/{journal_id}")
async def delete_entry(journal_id: str):
    """
    Deletes a journal entry from the archive.
    """
    from app.mcp.journal_server import delete_journal
    return {"status": delete_journal(journal_id)}

@app.get("/api/memories", response_model=list[MemoryFragment])
async def get_memory_insights():
    """
    Returns long-term memory patterns and summaries.
    """
    return list_memories()

@app.get("/api/audit", response_model=PersonaAudit)
async def get_persona_audit():
    """
    Returns a human-readable narrative and chart data of the user's intelligence state.
    """
    return await brain.get_human_readable_audit()

@app.get("/api/health")
def health_check():
    return {"status": "online", "service": "Auren Cognitive Backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
