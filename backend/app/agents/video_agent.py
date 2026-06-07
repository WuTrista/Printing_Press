from typing import Any

from .base import BaseAgent


class VideoAgent(BaseAgent):
    agent_name = "video"

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        return {
            "video_id": None,
            "video_url": None,
            "video_status": "mock",
            "video_message": "MVP 阶段：视频生成已跳过，流程结束。后续将接入视频生成 API。",
        }
