import json
from typing import Any

from .base import BaseAgent

STORYBOARD_SYSTEM = """你是一位专业的分镜师和视频导演，擅长将文字故事转化为可执行的视频分镜脚本。

要求：
1. 每个镜头时长3-8秒，总镜头数12-20个
2. 总时长控制在2-3分钟
3. 每个镜头必须包含完整的场景描述、运镜方式、人物动作、旁白、音效和字幕
4. 节奏要紧凑，每3-4个镜头要有情绪变化
5. image_prompt和video_prompt用英文撰写（方便后续对接视频生成API），其他字段用中文
6. 确保旁白（voiceover）与画面形成互补，不要描述画面中已经展示的内容

输出必须是严格的JSON格式：
{
  "shots": [
    {
      "shot_id": 1,
      "duration": 5,
      "scene": "场景描述",
      "camera": "远景，缓慢推进",
      "character_action": "人物在画面中的动作",
      "voiceover": "旁白文字",
      "image_prompt": "English prompt for image generation",
      "video_prompt": "English prompt for video generation",
      "sound": "音效描述",
      "subtitles": ["字幕行1", "字幕行2"],
      "emotional_label": "情绪标签"
    }
  ]
}"""


class StoryboardAgent(BaseAgent):
    agent_name = "storyboard"

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        full_story = state.get("full_story", "")
        characters = state.get("characters", [])
        hooks = state.get("hooks", [])

        if not full_story:
            return {"error": "故事内容为空，无法生成分镜"}

        user_prompt = f"""故事全文：
{full_story}

角色信息：{json.dumps(characters, ensure_ascii=False)}
关键钩子：{json.dumps(hooks, ensure_ascii=False)}
目标平台：抖音
预计时长：3分钟

请将以上故事转化为分镜脚本。"""

        result = await self.llm.chat_json(STORYBOARD_SYSTEM, user_prompt, temperature=0.6)

        shots = result.get("shots", [])
        total_duration = sum(s.get("duration", 0) for s in shots)

        return {
            "shots": shots,
            "total_duration": total_duration,
        }
