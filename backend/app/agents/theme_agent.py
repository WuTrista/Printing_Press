from typing import Any

from .base import BaseAgent


class ThemeAgent(BaseAgent):
    agent_name = "theme"

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        theme = state.get("theme", "").strip()
        if not theme:
            return {"error": "主题不能为空"}
        if len(theme) > 500:
            return {"error": "主题长度不能超过500字"}

        return {
            "theme": theme,
            "target_audience": "",
            "style": "",
            "selling_point": "",
            "keywords": [],
        }
