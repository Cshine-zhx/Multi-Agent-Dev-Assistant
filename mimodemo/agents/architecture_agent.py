import json
from typing import Dict, Any
from agents.base_agent import BaseAgent
from core.context import TaskContext

class ArchitectureAgent(BaseAgent):
    """架构设计 Agent - 生成模块依赖图和架构设计"""
    
    def __init__(self):
        super().__init__("架构设计Agent", temperature=0.2)
    
    def execute(self, context: TaskContext) -> Dict[str, Any]:
        """执行架构设计"""
        self.log("开始设计架构...")
        
        req_analysis = context.requirement_analysis
        tasks = req_analysis.get("technical_tasks", [])
        tech_stack = req_analysis.get("tech_stack_suggestion", "Python")
        
        system_prompt = """你是一位资深的系统架构师。基于需求分析结果，设计系统架构。
请以JSON格式返回：
{
    "architecture_style": "架构风格(如MVC/微服务/分层等)",
    "modules": [
        {
            "name": "模块名",
            "description": "模块职责",
            "dependencies": ["依赖的模块名"],
            "interfaces": ["提供的接口"]
        }
    ],
    "data_flow": ["数据流描述1", "数据流描述2"],
    "file_structure": [
        {"path": "文件路径", "description": "文件用途"}
    ],
    "key_design_decisions": ["设计决策1", ...],
    "architecture_diagram": "用文本描述的架构图"
}
只返回JSON，不要有其他内容。"""
        
        user_prompt = f"""基于以下需求分析结果设计架构：

需求摘要: {req_analysis.get('summary', '')}
技术栈建议: {tech_stack}
技术任务: {json.dumps(tasks, ensure_ascii=False)}
复杂度: {req_analysis.get('estimated_complexity', 'medium')}

请设计清晰的模块划分和依赖关系。"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            result = json.loads(json_str)
            self.log(f"架构设计完成，包含 {len(result.get('modules', []))} 个模块")
            return result
        except json.JSONDecodeError as e:
            self.log(f"解析结果失败: {e}")
            return {
                "architecture_style": "分层架构",
                "modules": [{"name": "main", "description": "主模块", "dependencies": [], "interfaces": []}],
                "file_structure": [{"path": "main.py", "description": "主程序"}],
                "raw_response": response
            }
