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
        TASK: Extract high-precision cognitive insights from user journal entries.

        AGENTIC REASONING PROTOCOL:
        1. REASONING TYPE: Identify reasoning mode ([EMOTIONAL_INFERENCE], [PATTERN_RECOGNITION], or [SEMANTIC_ANALYSIS]).
        2. THINKING: Before outputting JSON, explain your thinking step-by-step. Analyze tone, keywords, and implicit sentiment.
        3. INTERNAL SELF-CHECK: 
           - Verify if mood_score (-1 to 1) aligns with the detected sentiment.
           - Ensure topics are relevant and not generic.
        4. FALLBACK: If content is nonsensical, return mood_score: 0, sentiment: 'Neutral/Indeterminate', topics: [].

        OUTPUT FORMAT: Strict JSON matching the CognitiveInsight schema.
        """
        prompt = f"{system}\n\n### USER JOURNAL:\n{content}\n\n### INSTRUCTION:\nExecute reasoning protocol and extract insights."
        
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
        TASK: Translate binary cognitive vectors (m=[stability, energy, entropy]) into human-readable persona audits.

        AGENTIC REASONING PROTOCOL:
        1. REASONING TYPE: Performing [DATA_TRANSLATION] and [NARRATIVE_SYNTHESIS].
        2. THINKING:
           - Analyze m[0] (Stability/Mood): How has it changed?
           - Analyze m[1] (Energy/Focus): Is the user productive or stalled?
           - Analyze m[2] (Entropy/Stress): Is the cognitive environment stable or chaotic?
        3. INTERNAL SELF-CHECK: Ensure v values in mood_chart_data are exactly bounded [0.0, 1.0].
        4. FALLBACK: If vector data is corrupted, provide a 'System Re-Calibrating' narrative.

        OUTPUT FORMAT: Strict JSON matching the PersonaAudit schema.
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
        TASK: Suggest optimal activities based on cognitive state and environmental context.

        AGENTIC REASONING PROTOCOL:
        1. REASONING TYPE: Performing [CONTEXTUAL_MATCHING] and [INTERVENTION_RANKING].
        2. THINKING: 
           - Step 1: Filter possible interventions based on current mood (Stability).
           - Step 2: Further refine based on focus level (Energy) and environmental context (Weather/Time).
           - Step 3: Rank by impact_score.
        3. INTERNAL SELF-CHECK: Verify if the recommendation is safe for the user's current stress level (Entropy).
        4. FALLBACK: If no clear match, suggest 'Mindfulness Reflection' as a neutral baseline.

        OUTPUT FORMAT: Strict JSON matching the Recommendation schema.
        """
        prompt = f"{system}\n\n### STATE:\n{json.dumps(state.model_dump())}\n### CONTEXT:\n{json.dumps(context)}\n\n### INSTRUCTION:\nSuggest the optimal intervention."
        
        rec = await llm_client.chat(
            prompt=prompt,
            response_model=Recommendation
        )
        return [rec]

class AurenBrain:
    async def process_new_journal(self, journal_id: str):
        agent_logger.info(f"Brain: Processing journal {journal_id}")
        entry = get_journal_by_id(journal_id)
        if not entry:
            return None
        
        try:
            insight = await AnalysisAgent.analyze(entry.content)
            update_journal_insight(journal_id, insight)
            await MemoryAgent.update(insight)
            
            energy_shift = 0.6 if insight.mood_score > 0 else 0.4
            entropy_shift = 0.3 if insight.mood_score > 0 else 0.7
            normalized_mood = (insight.mood_score + 1) / 2
            
            delta = CognitiveDelta(
                mood_shift=[normalized_mood, energy_shift, entropy_shift],
                pattern_weights={t: 0.8 for t in insight.topics}
            )
            
            context = get_current_environment()
            current_state = get_optimized_state()
            new_m = [(current_state.m[i]*0.3 + delta.mood_shift[i]*0.7) for i in range(3)]
            predicted_state = CognitiveState(id=1, m=new_m, p=current_state.p or {})
            
            audit_task = AuditAgent.decompress(predicted_state)
            recs_task = RecommendationAgent.suggest(predicted_state, context)
            
            new_audit, new_recs = await asyncio.gather(audit_task, recs_task)
            evolve_state(delta, audit=new_audit, recs=new_recs)
            agent_logger.info("Brain: Agentic loop complete.")
            
            return insight
        except Exception as e:
            agent_logger.error(f"Brain Error: {str(e)}")
            raise e

    async def get_daily_suggestions(self) -> List[Recommendation]:
        cached = get_cached_recommendations()
        if cached:
            return [Recommendation.model_validate(r) for r in cached]
        return []

    async def get_human_readable_audit(self) -> PersonaAudit:
        cached = get_cached_audit()
        if cached:
            return PersonaAudit.model_validate(cached)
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
