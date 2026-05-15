import asyncio
import json
import httpx
import os
from typing import Any, Dict, List, Optional

from app.core.config import get_settings

settings = get_settings()

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "core", "prompts")


def _load_prompt(filename: str) -> str:
    path = os.path.join(PROMPTS_DIR, filename)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


class AIService:
    def __init__(self):
        self.api_key = settings.LLM_API_KEY
        self.base_url = settings.LLM_BASE_URL
        self.model = settings.LLM_MODEL
        self.timeout = settings.LLM_TIMEOUT
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout)
        # 限制并发请求数，防止同时大量调用 DeepSeek API 导致限流或超时
        self._semaphore = asyncio.Semaphore(5)

    async def chat_completion(self, messages: List[Dict[str, str]], max_retries: int = 2) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return None

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
        }

        async with self._semaphore:
            for attempt in range(max_retries + 1):
                try:
                    response = await self.client.post("/chat/completions", json=payload, headers=headers)
                    response.raise_for_status()
                    return response.json()
                except httpx.TimeoutException:
                    if attempt < max_retries:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    return None
                except Exception:
                    if attempt < max_retries:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    return None
            return None

    @staticmethod
    def _extract_json(text: str) -> Optional[Dict[str, Any]]:
        text = text.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        try:
            return json.loads(text)
        except Exception:
            return None

    async def recognize_objection(self, stage: str, description: str) -> Dict[str, Any]:
        if not self.api_key:
            return {
                "objection_type": {"name": "未知", "confidence": 0.0},
                "emotion": "平和",
                "keywords": [],
                "fallback": True,
            }

        intent_prompt = _load_prompt("intent_classification.txt").format(stage=stage, description=description)
        emotion_prompt = _load_prompt("emotion_detection.txt").format(description=description)

        intent_messages = [{"role": "user", "content": intent_prompt}]
        emotion_messages = [{"role": "user", "content": emotion_prompt}]

        intent_res, emotion_res = await asyncio.gather(
            self.chat_completion(intent_messages),
            self.chat_completion(emotion_messages),
        )

        intent_data = None
        if intent_res:
            content = intent_res.get("choices", [{}])[0].get("message", {}).get("content", "")
            intent_data = self._extract_json(content)

        emotion_data = None
        if emotion_res:
            content = emotion_res.get("choices", [{}])[0].get("message", {}).get("content", "")
            emotion_data = self._extract_json(content)

        if not intent_data:
            return {
                "objection_type": {"name": "未知", "confidence": 0.0},
                "emotion": emotion_data.get("emotion", "平和") if emotion_data else "平和",
                "keywords": [],
                "fallback": True,
            }

        return {
            "objection_type": {
                "name": intent_data.get("objection_type", "未知"),
                "confidence": intent_data.get("confidence", 0.0),
            },
            "emotion": emotion_data.get("emotion", "平和") if emotion_data else "平和",
            "keywords": intent_data.get("keywords", []),
            "fallback": False,
        }

    async def generate_script(self, stage: str, objection_type: str, strategy_points: str) -> str:
        prompt = _load_prompt("script_generation.txt").format(
            stage=stage,
            objection_type=objection_type,
            strategy_points=strategy_points,
        )
        if not prompt or not self.api_key:
            return ""

        messages = [{"role": "user", "content": prompt}]
        res = await self.chat_completion(messages)
        if not res:
            return ""

        content = res.get("choices", [{}])[0].get("message", {}).get("content", "")
        return content.strip()

    async def close(self):
        await self.client.aclose()


ai_service = AIService()
