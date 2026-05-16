import os
import json
from typing import List, Dict, Any
from datetime import datetime
from app.schemas.models import CognitiveInsight, Recommendation, UserContext
from app.schemas.cognitive import CognitiveState, PersonaAudit, CognitiveDelta
from app.mcp.journal_server import get_journal_by_id, update_journal_insight
from app.mcp.memory_server import (
    update_memory_fragment, 
    get_optimized_state, 
    evolve_state, 
    get_cached_audit, 
    get_cached_recommendations
)
from app.mcp.context_server import get_current_environment
from app.mcp.recommendation_server import record_intervention
from app.core.llm import llm_client
from app.core.logger import agent_logger

class AnalysisAgent:
    @staticmethod
    async def analyze(content: str) -> CognitiveInsight:
        agent_logger.info("AnalysisAgent: Starting behavioral extraction...")
        system = """
        ROLE: Auren Behavioral Intelligence Analyst.
        TASK: Extract cognitive insights from journal entries with high precision.
        """
        prompt = f"{system}\n\n### USER JOURNAL:\n{content}\n\n### INSTRUCTION:\nReason about the behavioral state and provide insights."
        
        return await llm_client.chat(
            prompt=prompt,
            response_model=CognitiveInsight
        )

class AuditAgent:
    @staticmethod
    async def decompress(state: CognitiveState) -> PersonaAudit:
        agent_logger.info("AuditAgent: Synthesizing cognitive narrative...")
        system = """
        ROLE: Auren Narrative Reflection Specialist.
        TASK: Translate binary cognitive vectors (m=[stability, energy, entropy]) into a human-readable audit.
        SCALE: v values in mood_chart_data MUST be between 0.0 and 1.0.
        """
        prompt = f"{system}\n\n### OPTIMIZED STATE:\n{json.dumps(state.model_dump())}\n\n### INSTRUCTION:\nDecompress this state into a human-readable audit."
        
        res = await llm_client.chat(
            prompt=prompt,
            response_model=PersonaAudit
        )
        # Grounding
        res.mood_chart_data = [
            {"day": "Stability", "v": state.m[0]},
            {"day": "Focus", "v": state.m[1]},
            {"day": "Stress", "v": state.m[2]}
        ]
        return res

class RecommendationAgent:
    @staticmethod
    async def suggest(state: CognitiveState, context: dict) -> List[Recommendation]:
        agent_logger.info("RecommendationAgent: Matching contextual interventions...")
        system = """
        ROLE: Auren Contextual Interventionist.
        TASK: Suggest optimal activities based on mood and context.
        """
        prompt = f"{system}\n\n### STATE:\n{json.dumps(state.model_dump())}\n### CONTEXT:\n{json.dumps(context)}\n\n### INSTRUCTION:\nSuggest the single best intervention."
        
        rec = await llm_client.chat(
            prompt=prompt,
            response_model=Recommendation
        )
        return [rec]

class AurenBrain:
    """
    The central coordinator for the Auren Cognitive System.
    """
    async def process_new_journal(self, journal_id: str):
        agent_logger.info(f"Brain: Processing journal {journal_id}")
        entry = get_journal_by_id(journal_id)
        if not entry:
            agent_logger.error(f"Brain: Journal {journal_id} not found.")
            return None
        
        try:
            # 1. Analyze (LLM Call 1)
            insight = await AnalysisAgent.analyze(entry.content)
            
            # 1.5 Update the journal with insights for the archive
            update_journal_insight(journal_id, insight)
            
            # 2. Update descriptive fragments
            await MemoryAgent.update(insight)
            
            # 3. Calculate Vector Delta
            energy_shift = 0.6 if insight.mood_score > 0 else 0.4
            entropy_shift = 0.3 if insight.mood_score > 0 else 0.7
            normalized_mood = (insight.mood_score + 1) / 2
            
            delta = CognitiveDelta(
                mood_shift=[normalized_mood, energy_shift, entropy_shift],
                pattern_weights={t: 0.8 for t in insight.topics}
            )
            
            # 4. Synthesize updated Audit and Recommendations (LLM Calls 2 & 3 - but ONLY on new input!)
            # We fetch the current environment for the recommendation
            context = get_current_environment()
            
            # We predict the future state for the audit synthesis
            current_state = get_optimized_state()
            new_m = [(current_state.m[i]*0.3 + delta.mood_shift[i]*0.7) for i in range(3)]
            predicted_state = CognitiveState(id=1, m=new_m, p=current_state.p or {})
            
            # Run Audit and Recommendations in parallel
            audit_task = AuditAgent.decompress(predicted_state)
            recs_task = RecommendationAgent.suggest(predicted_state, context)
            
            new_audit, new_recs = await asyncio.gather(audit_task, recs_task)
            
            # 5. Commit everything to DB in ONE evolution call
            evolve_state(delta, audit=new_audit, recs=new_recs)
            agent_logger.info("Brain: Full agentic loop complete. State evolved and cached.")
            
            return insight
        except Exception as e:
            agent_logger.error(f"Brain Error: {str(e)}")
            raise e

    async def get_daily_suggestions(self) -> List[Recommendation]:
        # Return cached if available, otherwise fallback to empty (since synthesis happens on journal)
        cached = get_cached_recommendations()
        if cached:
            return [Recommendation.model_validate(r) for r in cached]
        return []

    async def get_human_readable_audit(self) -> PersonaAudit:
        # Return cached if available, otherwise synthesized default
        cached = get_cached_audit()
        if cached:
            return PersonaAudit.model_validate(cached)
        
        # Fallback for first-run
        state = get_optimized_state()
        return await AuditAgent.decompress(state)

class MemoryAgent:
    @staticmethod
    async def update(insight: CognitiveInsight):
        for signal in insight.behavioral_signals:
            update_memory_fragment(
                content=f"User shows signs of being {signal} recently.",
                kind="pattern",
                metadata={"source": "analysis"}
            )

import asyncio
