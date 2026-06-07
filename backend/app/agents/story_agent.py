import json
from typing import Any

from .base import BaseAgent

WORLD_SETTING_SYSTEM = """你是一位专业的世界观架构师，擅长为短篇小说构建引人入胜的世界设定。
根据给定的主题，设计一个完整的世界观，包括时代背景、地点、世界规则、氛围和关键元素。
输出必须是严格的JSON格式：{"setting_name": "...", "era": "...", "location": "...", "rules": "...", "atmosphere": "...", "key_elements": ["...", "..."]}"""

CHARACTER_SYSTEM = """你是一位专业的角色设计师，擅长创建生动的虚构人物。
根据给定的主题和世界观，设计2-3个核心角色。每个角色包含姓名、角色定位、性格特征、外貌描述、背景故事、核心动机、角色弧线。
输出必须是严格的JSON数组格式：[{"name": "...", "role": "...", "archetype": "...", "appearance": "...", "personality": "...", "background": "...", "motivation": "...", "arc": "..."}]"""

OUTLINE_SYSTEM = """你是一位专业的故事策划师，擅长为短视频故事构建紧凑的叙事结构。
根据给定的主题、世界观和角色，设计一个3-5个章节的故事大纲。每个章节包含章节号、标题、摘要、关键事件、情绪节拍。
故事总时长预计3分钟（约3000字），节奏要紧凑，每300字至少有一个钩子。
输出必须是严格的JSON数组格式：[{"chapter_number": 1, "title": "...", "summary": "...", "key_events": ["..."], "emotional_beat": "..."}]"""

PLOT_SYSTEM = """你是一位专业的剧情设计师，擅长设计情节节点和冲突。
根据给定的故事大纲，展开详细的情节节点。每个节点包含节点ID、所属章节、描述、冲突类型、转折点、焦点角色、情绪标签、强度(1-10)。
输出必须是严格的JSON数组格式：[{"node_id": "...", "chapter": 1, "description": "...", "conflict": "...", "turning_point": "...", "character_focus": "...", "emotion": "...", "intensity": N}]"""

STORY_SYSTEM = """你是一位专业的中文短篇小说作家，擅长创作适合短视频平台的故事内容。

写作要求：
1. 语言简洁有力，避免冗长描述
2. 每300字内必须有一个吸引点（悬念、反转、冲突、金句）
3. 开头3句话内建立冲突或悬念
4. 以强钩子结尾，让读者想看下去
5. 适合配音朗读，句子朗朗上口
6. 全文控制在2000-3000字
7. 符合抖音平台内容规范，不含违规内容

根据给定的主题、世界观、人物设定、大纲和情节节点，写出一篇完整的短篇小说。
输出格式：纯文本，段落之间用空行分隔。不要加任何标题或标记。"""

RHYTHM_SYSTEM = """你是一位专业的文本编辑器，擅长优化故事节奏。
对以下故事进行节奏优化：
1. 强化开头，确保前100字内建立冲突或悬念
2. 检查每300字是否有钩子，如缺少则添加
3. 删除拖沓的段落
4. 确保高潮部分的情绪强度足够
5. 优化结尾，让读者有想看下一集的冲动
输出格式：直接输出优化后的完整故事文本，不要加任何解释。"""


class StoryAgent(BaseAgent):
    agent_name = "story"

    async def generate_world_setting(self, theme: str) -> dict:
        user_prompt = f"主题：{theme}\n请为这个故事设计世界观。"
        result = await self.llm.chat_json(WORLD_SETTING_SYSTEM, user_prompt, temperature=0.8)
        return result

    async def generate_characters(self, theme: str, world: dict) -> list[dict]:
        user_prompt = f"主题：{theme}\n世界观：{json.dumps(world, ensure_ascii=False)}\n请为这个故事设计角色。"
        result = await self.llm.chat_json(CHARACTER_SYSTEM, user_prompt, temperature=0.8)
        if isinstance(result, dict):
            result = [result]
        return result

    async def generate_outline(self, theme: str, world: dict, chars: list[dict]) -> list[dict]:
        user_prompt = f"主题：{theme}\n世界观：{json.dumps(world, ensure_ascii=False)}\n角色：{json.dumps(chars, ensure_ascii=False)}\n请设计故事大纲。"
        result = await self.llm.chat_json(OUTLINE_SYSTEM, user_prompt, temperature=0.8)
        if isinstance(result, dict):
            result = [result]
        return result

    async def generate_plot_nodes(self, outline: list[dict]) -> list[dict]:
        user_prompt = f"大纲：{json.dumps(outline, ensure_ascii=False)}\n请展开情节节点。"
        result = await self.llm.chat_json(PLOT_SYSTEM, user_prompt, temperature=0.8)
        if isinstance(result, dict):
            result = [result]
        return result

    async def generate_full_story(
        self, theme: str, world: dict, chars: list[dict],
        outline: list[dict], plot_nodes: list[dict],
    ) -> str:
        user_prompt = f"""主题：{theme}
世界观：{json.dumps(world, ensure_ascii=False)}
角色：{json.dumps(chars, ensure_ascii=False)}
大纲：{json.dumps(outline, ensure_ascii=False)}
情节节点：{json.dumps(plot_nodes, ensure_ascii=False)}

请根据以上设定写出完整故事。"""
        return await self.llm.chat(STORY_SYSTEM, user_prompt, temperature=0.7, max_tokens=4096)

    async def optimize_rhythm(self, story: str) -> str:
        user_prompt = f"以下是需要优化的故事：\n\n{story}"
        return await self.llm.chat(RHYTHM_SYSTEM, user_prompt, temperature=0.5, max_tokens=4096)

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        theme = state.get("theme", "")
        if not theme:
            return {"error": "主题不能为空"}

        world = await self.generate_world_setting(theme)
        characters = await self.generate_characters(theme, world)
        outline = await self.generate_outline(theme, world, characters)
        plot_nodes = await self.generate_plot_nodes(outline)
        full_story = await self.generate_full_story(theme, world, characters, outline, plot_nodes)
        optimized_story = await self.optimize_rhythm(full_story)

        emotional_curve = [
            {"position": f"节点{pn['node_id']}", "emotion": pn.get("emotion", ""), "intensity": pn.get("intensity", 5)}
            for pn in plot_nodes
        ]

        hooks = self._extract_hooks(optimized_story, outline)

        return {
            "world_setting": world,
            "characters": characters,
            "outline": outline,
            "plot_nodes": plot_nodes,
            "full_story": optimized_story,
            "emotional_curve": emotional_curve,
            "hooks": hooks,
            "rhythm_optimized": True,
        }

    def _extract_hooks(self, story: str, outline: list[dict]) -> list[str]:
        hooks = []
        first_line = story.strip().split("\n")[0]
        if first_line and len(first_line) > 5:
            hooks.append(f"开头钩子：{first_line[:100]}")
        for ch in outline:
            if isinstance(ch, dict) and ch.get("key_events"):
                for event in ch["key_events"]:
                    if isinstance(event, str) and len(event) > 5:
                        hooks.append(f"第{ch.get('chapter_number', '?')}章钩子：{event[:100]}")
        return hooks
