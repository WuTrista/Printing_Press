from abc import ABC, abstractmethod
from typing import Any

from ..llm.client import LLMClient


class BaseAgent(ABC):
    agent_name: str = "base"

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    @abstractmethod
    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        ...
