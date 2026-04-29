from typing import Dict, Any, Optional
from datetime import datetime
from core.context import TaskContext
from agents import (
    RequirementAgent,
    ArchitectureAgent,
    CodeAgent,
    ReviewAgent,
    TestAgent
)

class AgentOrchestrator:
    """Agent 协作调度器 - 管理多 Agent 的执行流程"""
    
    def __init__(self):
        self.agents = {
            "requirement": RequirementAgent(),
            "architecture": ArchitectureAgent(),
            "code": CodeAgent(),
            "review": ReviewAgent(),
            "test": TestAgent(),
        }
        self.max_retries = 2
    
    def execute_pipeline(self, user_requirement: str, task_id: Optional[str] = None) -> TaskContext:
        """执行完整的开发流水线"""
        
        # 创建任务上下文
        context = TaskContext(
            task_id=task_id or f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            user_requirement=user_requirement
        )
        
        print(f"\n{'='*60}")
        print(f"开始执行任务: {context.task_id}")
        print(f"{'='*60}\n")
        
        try:
            # 阶段1: 需求分析
            print("-" * 40)
            req_result = self.agents["requirement"].execute(context)
            context.update_stage("requirement", req_result)
            print()
            
            # 阶段2: 架构设计
            print("-" * 40)
            arch_result = self.agents["architecture"].execute(context)
            context.update_stage("architecture", arch_result)
            print()
            
            # 阶段3: 代码生成
            print("-" * 40)
            code_result = self.agents["code"].execute(context)
            context.update_stage("code", code_result)
            print()
            
            # 阶段4: 代码审查
            print("-" * 40)
            review_result = self.agents["review"].execute(context)
            context.update_stage("review", review_result)
            print()
            
            # 如果审查未通过，尝试修复
            retry_count = 0
            while not review_result.get("passed", False) and retry_count < self.max_retries:
                print(f"代码审查未通过，尝试修复 (第 {retry_count + 1} 次)...")
                # 这里可以实现自动修复逻辑
                # 简化版本：重新生成代码
                code_result = self.agents["code"].execute(context)
                context.update_stage("code", code_result)
                review_result = self.agents["review"].execute(context)
                context.update_stage("review", review_result)
                retry_count += 1
            
            # 阶段5: 测试验证
            print("-" * 40)
            test_result = self.agents["test"].execute(context)
            context.update_stage("test", test_result)
            print()
            
        except Exception as e:
            context.add_error(f"Pipeline execution failed: {str(e)}")
            print(f"错误: {e}")
        
        print(f"{'='*60}")
        print(f"任务完成: {context.task_id}")
        print(f"{'='*60}\n")
        
        return context
    
    def execute_single_stage(self, context: TaskContext, stage: str) -> TaskContext:
        """执行单个阶段"""
        if stage not in self.agents:
            raise ValueError(f"Unknown stage: {stage}")
        
        agent = self.agents[stage]
        result = agent.execute(context)
        context.update_stage(stage, result)
        
        return context
    
    def get_pipeline_status(self, context: TaskContext) -> Dict[str, Any]:
        """获取流水线状态"""
        return {
            "task_id": context.task_id,
            "current_stage": context.current_stage,
            "completed_stages": context.completed_stages,
            "progress": len(context.completed_stages) / 5 * 100,
            "has_errors": len(context.errors) > 0,
            "errors": context.errors
        }
