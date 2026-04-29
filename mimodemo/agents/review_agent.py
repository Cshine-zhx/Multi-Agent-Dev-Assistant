import json
from typing import Dict, Any
from agents.base_agent import BaseAgent
from core.context import TaskContext

class ReviewAgent(BaseAgent):
    """代码审查 Agent - 进行多维度质量检查"""
    
    def __init__(self):
        super().__init__("代码审查Agent", temperature=0.2)
    
    def execute(self, context: TaskContext) -> Dict[str, Any]:
        """执行代码审查"""
        self.log("开始代码审查...")
        
        generated_code = context.generated_code
        review_results = {
            "overall_score": 0,
            "file_reviews": [],
            "issues": [],
            "suggestions": [],
            "passed": False
        }
        
        total_score = 0
        file_count = 0
        
        for file_path, code in generated_code.items():
            file_review = self._review_single_file(file_path, code)
            review_results["file_reviews"].append(file_review)
            total_score += file_review.get("score", 0)
            file_count += 1
            
            # 收集问题
            for issue in file_review.get("issues", []):
                review_results["issues"].append(f"[{file_path}] {issue}")
            
            # 收集建议
            for suggestion in file_review.get("suggestions", []):
                review_results["suggestions"].append(f"[{file_path}] {suggestion}")
        
        # 计算总体分数
        if file_count > 0:
            review_results["overall_score"] = round(total_score / file_count, 1)
        
        # 判断是否通过（分数>=7且没有严重问题）
        critical_issues = [i for i in review_results["issues"] if "严重" in i or "critical" in i.lower()]
        review_results["passed"] = review_results["overall_score"] >= 7 and len(critical_issues) == 0
        
        self.log(f"代码审查完成，总体评分: {review_results['overall_score']}/10，{'通过' if review_results['passed'] else '未通过'}")
        return review_results
    
    def _review_single_file(self, file_path: str, code: str) -> Dict[str, Any]:
        """审查单个文件"""
        
        system_prompt = """你是一位严格的代码审查专家。请对代码进行多维度质量检查。
请以JSON格式返回审查结果：
{
    "score": 0-10的评分,
    "summary": "审查摘要",
    "dimensions": {
        "readability": "可读性评分及说明",
        "maintainability": "可维护性评分及说明",
        "efficiency": "效率评分及说明",
        "security": "安全性评分及说明",
        "correctness": "正确性评分及说明"
    },
    "issues": ["问题1", "问题2"],
    "suggestions": ["建议1", "建议2"],
    "good_practices": ["做得好的地方1", ...]
}
只返回JSON，不要有其他内容。"""
        
        user_prompt = f"请审查以下代码文件：\n\n文件路径: {file_path}\n\n代码:\n```\n{code[:3000]}\n```"
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            return json.loads(json_str)
        except json.JSONDecodeError:
            return {
                "score": 5,
                "summary": "解析审查结果失败",
                "dimensions": {},
                "issues": ["无法解析审查结果"],
                "suggestions": [],
                "good_practices": [],
                "raw_response": response[:500]
            }
