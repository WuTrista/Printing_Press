import json
import os
from typing import Any

import yaml

from .base import BaseAgent

RULES_PATH = os.path.join(os.path.dirname(__file__), "..", "reviews", "review_rules.yaml")


class ReviewAgent(BaseAgent):
    agent_name = "review"

    def __init__(self, llm_client):
        super().__init__(llm_client)
        self.rules = self._load_rules()

    def _load_rules(self) -> dict:
        with open(RULES_PATH, "r") as f:
            return yaml.safe_load(f)

    async def execute_one_rule(
        self, rule_name: str, rule: dict, content: str, context: dict,
    ) -> dict:
        prompt = rule.get("prompt_template", "")
        user_prompt = f"""请评审以下{rule.get('name', rule_name)}：

内容：
{content}

上下文信息：{json.dumps(context, ensure_ascii=False)}"""

        try:
            result = await self.llm.chat_json(
                prompt, user_prompt, temperature=0.1,
            )
            return {
                "rule_name": rule_name,
                "name": rule.get("name", rule_name),
                "weight": rule.get("weight", 0),
                "score": result.get("score", 0),
                "passed": result.get("passed", True),
                "issues": result.get("issues", []),
                "raw_response": json.dumps(result, ensure_ascii=False),
            }
        except Exception as e:
            return {
                "rule_name": rule_name,
                "name": rule.get("name", rule_name),
                "weight": rule.get("weight", 0),
                "score": 0,
                "passed": False,
                "issues": [f"评审出错: {str(e)}"],
                "raw_response": str(e),
            }

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        target_type = state.get("review_target", "story")
        rules_section = self.rules.get("text_rules", {})

        if target_type == "story":
            content = state.get("full_story", "")
            context = {
                "theme": state.get("theme", ""),
                "characters": [c.get("name", "") for c in state.get("characters", [])],
                "outline": [o.get("title", "") for o in state.get("outline", [])],
            }
        elif target_type == "storyboard":
            content = json.dumps(state.get("shots", []), ensure_ascii=False)
            context = {"total_duration": state.get("total_duration", 0)}
        else:
            content = ""
            context = {}

        if not content:
            return {
                "overall_score": 0,
                "passed": False,
                "rule_results": {},
                "problems": [{"title": "内容为空", "severity": "high", "detail": "没有可评审的内容"}],
                "suggestions": [],
            }

        rule_results = {}
        total_weight = 0
        weighted_score = 0
        all_problems = []
        all_suggestions = []

        for rule_name, rule in rules_section.items():
            if not rule.get("enabled", True):
                continue
            result = await self.execute_one_rule(rule_name, rule, content, context)
            rule_results[rule_name] = result
            weight = rule.get("weight", 0)
            total_weight += weight
            weighted_score += result["score"] * weight

            for issue in result.get("issues", []):
                all_problems.append({
                    "title": f"[{rule.get('name', rule_name)}] {issue}",
                    "severity": "medium",
                    "detail": issue,
                })

            if result["score"] < 60:
                all_suggestions.append(f"需要改进{rule.get('name', rule_name)}")

        overall_score = round(weighted_score / total_weight) if total_weight > 0 else 0

        return {
            "overall_score": overall_score,
            "passed": overall_score >= 70,
            "rule_results": rule_results,
            "problems": all_problems,
            "suggestions": all_suggestions,
        }
