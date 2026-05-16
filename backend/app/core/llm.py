import os
import json
import asyncio
from typing import Type, TypeVar, Any
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv
from .logger import agent_logger

load_dotenv()

T = TypeVar("T", bound=BaseModel)

class LLMClient:
    """
    Direct Gemini V2 interaction with high-visibility agentic loop logging.
    """
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_id = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
        self.client = genai.Client(api_key=self.api_key, http_options={'api_version': 'v1beta'})
        
    def _clean_schema(self, schema: dict) -> dict:
        """
        Recursively removes 'additionalProperties' from the schema.
        Gemini Developer API strictly forbids this field in JSON schemas.
        """
        if isinstance(schema, dict):
            schema.pop("additionalProperties", None)
            for value in schema.values():
                self._clean_schema(value)
        elif isinstance(schema, list):
            for item in schema:
                self._clean_schema(item)
        return schema

    async def chat(self, prompt: str, response_model: Type[T], tools: list = None) -> T:
        """
        Executes a chat completion with explicit tags for the agentic loop.
        """
        transaction_id = f"TXN-{os.urandom(4).hex().upper()}"
        agent_logger.info(f"[{transaction_id}] >>> [LLM_QUERY_START]")
        agent_logger.info(f"[{transaction_id}] Model: {self.model_id}")
        agent_logger.info(f"[{transaction_id}] Query Context: {prompt[:800]}...")

        schema = self._clean_schema(response_model.model_json_schema())
        
        try:
            # 1. Initiate Generation
            agent_logger.info(f"[{transaction_id}] --- [EXECUTING_AGENTIC_LOOP] ---")
            
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=schema,
                    tools=tools
                )
            )
            
            # 2. Log Internal Activity (Tools + Reasoning)
            if response.candidates:
                for cand in response.candidates:
                    if cand.content and cand.content.parts:
                        for part in cand.content.parts:
                            if part.function_call:
                                agent_logger.info(f"[{transaction_id}] [TOOL_INVOCATION] -> {part.function_call.name}({part.function_call.args})")
                            if part.function_response:
                                agent_logger.info(f"[{transaction_id}] [TOOL_OUTPUT] <- [{part.function_response.name}] {json.dumps(part.function_response.response)}")
            
            # 3. Log Final Synthesis
            raw_text = response.text
            agent_logger.info(f"[{transaction_id}] [LLM_RAW_RESPONSE] -> {raw_text}")
            
            parsed = response_model.model_validate_json(raw_text)
            agent_logger.info(f"[{transaction_id}] <<< [LLM_QUERY_SUCCESS]")
            return parsed
            
        except Exception as e:
            agent_logger.error(f"[{transaction_id}] !!! [LLM_QUERY_CRITICAL_FAILURE]")
            agent_logger.error(f"[{transaction_id}] Trace: {str(e)}")
            raise e

# Singleton Instance
llm_client = LLMClient()
