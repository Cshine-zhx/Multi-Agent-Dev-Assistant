#!/usr/bin/env python3
"""
多 Agent 协作开发助手 - 使用示例
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.orchestrator import AgentOrchestrator


def demo_simple():
    """简单示例：创建一个待办事项管理器"""
    requirement = """
    创建一个命令行待办事项管理器，支持以下功能：
    1. 添加待办事项（标题、优先级、截止日期）
    2. 查看所有待办事项列表
    3. 标记待办事项为已完成
    4. 删除待办事项
    5. 数据保存到本地 JSON 文件
    """
    
    print("="*60)
    print("示例1: 待办事项管理器")
    print("="*60)
    print(f"需求: {requirement}\n")
    
    orchestrator = AgentOrchestrator()
    context = orchestrator.execute_pipeline(requirement)
    
    return context


def demo_api():
    """示例：创建一个 REST API"""
    requirement = """
    使用 Python FastAPI 创建一个用户管理 API，包含：
    1. 用户注册接口（POST /users）
    2. 用户登录接口（POST /login）
    3. 获取用户信息接口（GET /users/{id}）
    4. 更新用户信息接口（PUT /users/{id}）
    5. 使用 SQLite 作为数据库
    6. 包含 JWT 认证
    """
    
    print("\n" + "="*60)
    print("示例2: REST API 服务")
    print("="*60)
    print(f"需求: {requirement}\n")
    
    orchestrator = AgentOrchestrator()
    context = orchestrator.execute_pipeline(requirement)
    
    return context


def demo_data_processing():
    """示例：数据处理脚本"""
    requirement = """
    创建一个 CSV 数据处理工具，功能包括：
    1. 读取 CSV 文件
    2. 数据清洗（去除空值、格式标准化）
    3. 数据统计分析（平均值、最大值、最小值）
    4. 生成可视化图表（柱状图、折线图）
    5. 将处理结果保存为新的 CSV 和图表图片
    """
    
    print("\n" + "="*60)
    print("示例3: 数据处理工具")
    print("="*60)
    print(f"需求: {requirement}\n")
    
    orchestrator = AgentOrchestrator()
    context = orchestrator.execute_pipeline(requirement)
    
    return context


def main():
    """运行示例"""
    print("""
╔══════════════════════════════════════════════════════════╗
║              多 Agent 协作开发助手 - 示例演示               ║
╚══════════════════════════════════════════════════════════╝
""")
    
    # 检查 API Key
    if not os.getenv("OPENAI_API_KEY"):
        print("警告: 未设置 OPENAI_API_KEY 环境变量")
        print("请设置环境变量后再运行示例\n")
        print("例如:")
        print("  export OPENAI_API_KEY='your-api-key'")
        print("  或创建 .env 文件\n")
        return
    
    # 运行示例
    print("请选择要运行的示例:")
    print("1. 待办事项管理器")
    print("2. REST API 服务")
    print("3. 数据处理工具")
    print("4. 运行所有示例")
    print("0. 退出")
    
    choice = input("\n请输入选项 (0-4): ").strip()
    
    if choice == "1":
        demo_simple()
    elif choice == "2":
        demo_api()
    elif choice == "3":
        demo_data_processing()
    elif choice == "4":
        demo_simple()
        demo_api()
        demo_data_processing()
    else:
        print("退出")


if __name__ == "__main__":
    main()
