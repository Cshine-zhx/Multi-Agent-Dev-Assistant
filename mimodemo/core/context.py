from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class TaskContext:
    """任务上下文，用于 Agent 间共享信息"""
    task_id: str
    user_requirement: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    # 各阶段输出
    requirement_analysis: Dict[str, Any] = field(default_factory=dict)
    architecture_design: Dict[str, Any] = field(default_factory=dict)
    generated_code: Dict[str, str] = field(default_factory=dict)
    review_result: Dict[str, Any] = field(default_factory=dict)
    test_result: Dict[str, Any] = field(default_factory=dict)
    
    # 执行状态
    current_stage: str = "pending"
    completed_stages: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "user_requirement": self.user_requirement,
            "created_at": self.created_at.isoformat(),
            "requirement_analysis": self.requirement_analysis,
            "architecture_design": self.architecture_design,
            "generated_code": self.generated_code,
            "review_result": self.review_result,
            "test_result": self.test_result,
            "current_stage": self.current_stage,
            "completed_stages": self.completed_stages,
            "errors": self.errors,
        }
    
    def update_stage(self, stage: str, data: Any):
        """更新阶段数据"""
        self.current_stage = stage
        if stage not in self.completed_stages:
            self.completed_stages.append(stage)
        
        # 根据阶段更新对应字段
        stage_map = {
            "requirement": "requirement_analysis",
            "architecture": "architecture_design",
            "code": "generated_code",
            "review": "review_result",
            "test": "test_result",
        }
        if stage in stage_map:
            setattr(self, stage_map[stage], data)
    
    def add_error(self, error: str):
        """添加错误信息"""
        self.errors.append(f"[{datetime.now().isoformat()}] {error}")
    
    def get_summary(self) -> str:
        """获取任务摘要"""
        summary = f"""
任务ID: {self.task_id}
需求: {self.user_requirement[:100]}...
当前阶段: {self.current_stage}
已完成: {', '.join(self.completed_stages)}
代码文件数: {len(self.generated_code)}
错误数: {len(self.errors)}
"""
        return summary
