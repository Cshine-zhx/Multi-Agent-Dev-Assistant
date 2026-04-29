import json
from typing import Dict, Any
from agents.base_agent import BaseAgent
from core.context import TaskContext

class RequirementAgent(BaseAgent):
    """需求分析 Agent - 将用户需求拆解为技术任务"""
    
    def __init__(self):
        super().__init__("需求分析Agent", temperature=0.3)
    
    def execute(self, context: TaskContext) -> Dict[str, Any]:
        """执行需求分析"""
        self.log("开始分析需求...")
        
        system_prompt = """你是一位专业的需求分析师。你的任务是将用户的需求拆解为清晰的技术任务。
请分析用户需求，提取以下信息并以JSON格式返回：
{
    "summary": "需求摘要",
    "functional_requirements": ["功能需求1", "功能需求2", ...],
    "non_functional_requirements": ["非功能需求1", ...],
    "technical_tasks": [
        {"name": "任务名称", "description": "任务描述", "priority": "high/medium/low"}
    ],
    "tech_stack_suggestion": "建议的技术栈",
    "potential_challenges": ["可能的挑战1", ...],
    "estimated_complexity": "simple/medium/complex"
}
只返回JSON，不要有其他内容。"""
        
        user_prompt = f"请分析以下需求：\n\n{context.user_requirement}"
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            # 提取 JSON
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            result = json.loads(json_str)
            self.log(f"需求分析完成，识别出 {len(result.get('technical_tasks', []))} 个技术任务")
            return result
        except json.JSONDecodeError as e:
            self.log(f"解析结果失败: {e}")
            return {
                "summary": context.user_requirement[:100],
                "functional_requirements": [context.user_requirement],
                "technical_tasks": [{"name": "实现需求", "description": context.user_requirement, "priority": "high"}],
                "estimated_complexity": "medium",
                "raw_response": response
            }
