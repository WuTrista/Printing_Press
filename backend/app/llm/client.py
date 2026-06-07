import json
import asyncio

from openai import AsyncOpenAI

from ..config import Settings

settings = Settings()


class LLMClient:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
            timeout=120.0,
            max_retries=3,
        )
        self.model = settings.deepseek_model
        self.default_max_tokens = settings.llm_max_tokens
        self.default_temperature = settings.llm_temperature

    async def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature if temperature is not None else self.default_temperature,
            max_tokens=max_tokens or self.default_max_tokens,
        )
        await asyncio.sleep(1)  # Rate limit guard
        return response.choices[0].message.content

    async def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
    ) -> dict:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature if temperature is not None else 0.1,
            response_format={"type": "json_object"},
        )
        await asyncio.sleep(1)  # Rate limit guard
        return json.loads(response.choices[0].message.content)
