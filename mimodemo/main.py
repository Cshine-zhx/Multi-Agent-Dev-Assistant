#!/usr/bin/env python3
"""
多 Agent 协作开发助手 - 主入口
"""
import os
import sys
import argparse
import json
from datetime import datetime

from core.orchestrator import AgentOrchestrator
from core.context import TaskContext


def print_banner():
    """打印欢迎信息"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║           多 Agent 协作开发助手 (Multi-Agent Dev)          ║
║                                                          ║
║  需求分析 → 架构设计 → 代码生成 → 代码审查 → 测试验证       ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def save_results(context: TaskContext, output_dir: str = "output"):
    """保存执行结果"""
    # 创建输出目录
    task_dir = os.path.join(output_dir, context.task_id)
    os.makedirs(task_dir, exist_ok=True)
    
    # 保存完整上下文
    context_file = os.path.join(task_dir, "context.json")
    with open(context_file, "w", encoding="utf-8") as f:
        json.dump(context.to_dict(), f, ensure_ascii=False, indent=2)
    
    # 保存生成的代码
    if context.generated_code:
        code_dir = os.path.join(task_dir, "code")
        os.makedirs(code_dir, exist_ok=True)
        for file_path, code in context.generated_code.items():
            full_path = os.path.join(code_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(code)
    
    # 保存测试代码
    if context.test_result and "test_files" in context.test_result:
        test_dir = os.path.join(task_dir, "tests")
        os.makedirs(test_dir, exist_ok=True)
        for file_path, code in context.test_result["test_files"].items():
            full_path = os.path.join(test_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(code)
    
    # 保存摘要报告
    report_file = os.path.join(task_dir, "report.md")
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(generate_report(context))
    
    print(f"\n结果已保存到: {task_dir}")
    return task_dir


def generate_report(context: TaskContext) -> str:
    """生成执行报告"""
    report = f"""# 多 Agent 协作开发报告

## 任务信息
- **任务ID**: {context.task_id}
- **创建时间**: {context.created_at}
- **需求**: {context.user_requirement}

## 执行摘要
- **已完成阶段**: {', '.join(context.completed_stages)}
- **当前阶段**: {context.current_stage}
- **代码文件数**: {len(context.generated_code)}

## 需求分析
```json
{json.dumps(context.requirement_analysis, ensure_ascii=False, indent=2)}
```

## 架构设计
```json
{json.dumps(context.architecture_design, ensure_ascii=False, indent=2)}
```

## 代码审查结果
- **总体评分**: {context.review_result.get('overall_score', 'N/A')}/10
- **是否通过**: {'是' if context.review_result.get('passed', False) else '否'}
- **问题数**: {len(context.review_result.get('issues', []))}
- **建议数**: {len(context.review_result.get('suggestions', []))}

## 测试结果
- **测试用例数**: {context.test_result.get('execution_result', {}).get('total', 0)}
- **通过**: {context.test_result.get('execution_result', {}).get('passed', 0)}
- **失败**: {context.test_result.get('execution_result', {}).get('failed', 0)}
- **覆盖率**: {context.test_result.get('execution_result', {}).get('coverage', 0)}%
- **全部通过**: {'是' if context.test_result.get('all_passed', False) else '否'}

## 生成的文件
"""
    for file_path in context.generated_code.keys():
        report += f"- `{file_path}`\n"
    
    if context.errors:
        report += "\n## 错误日志\n"
        for error in context.errors:
            report += f"- {error}\n"
    
    return report


def interactive_mode():
    """交互模式"""
    print_banner()
    print("进入交互模式，请输入你的开发需求（输入 'quit' 退出）：\n")
    
    orchestrator = AgentOrchestrator()
    
    while True:
        try:
            user_input = input(">>> ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("再见！")
                break
            
            if not user_input:
                continue
            
            # 执行流水线
            context = orchestrator.execute_pipeline(user_input)
            
            # 保存结果
            save_results(context)
            
            # 打印摘要
            print("\n" + "="*60)
            print("执行摘要:")
            print(context.get_summary())
            print("="*60 + "\n")
            
        except KeyboardInterrupt:
            print("\n操作已取消")
            break
        except Exception as e:
            print(f"错误: {e}")


def single_run(requirement: str, output_dir: str = "output"):
    """单次运行模式"""
    print_banner()
    
    orchestrator = AgentOrchestrator()
    context = orchestrator.execute_pipeline(requirement)
    
    # 保存结果
    task_dir = save_results(context, output_dir)
    
    # 打印摘要
    print("\n" + "="*60)
    print("执行摘要:")
    print(context.get_summary())
    print("="*60)
    print(f"\n详细结果请查看: {task_dir}")
    
    return context


def main():
    parser = argparse.ArgumentParser(description="多 Agent 协作开发助手")
    parser.add_argument(
        "--requirement", "-r",
        type=str,
        help="开发需求描述"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="output",
        help="输出目录 (默认: output)"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="进入交互模式"
    )
    
    args = parser.parse_args()
    
    # 检查 API Key
    if not os.getenv("OPENAI_API_KEY"):
        print("警告: 未设置 OPENAI_API_KEY 环境变量")
        print("请在 .env 文件中设置或使用环境变量导出\n")
    
    if args.interactive or (not args.requirement):
        interactive_mode()
    else:
        single_run(args.requirement, args.output)


if __name__ == "__main__":
    main()
