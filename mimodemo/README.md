# 多 Agent 协作开发助手

基于多 Agent 架构的智能开发协作系统，实现从需求分析到测试验证的全流程自动化。

## 核心特性

### 🤖 多 Agent 协作
- **需求分析 Agent** - 将用户需求拆解为技术任务
- **架构设计 Agent** - 设计系统架构和模块划分
- **代码生成 Agent** - 编写可运行的代码
- **代码审查 Agent** - 多维度质量检查
- **测试验证 Agent** - 自动生成并执行测试用例

### 🔄 智能工作流
- 长链推理实现任务分解与依赖管理
- 代码审查失败自动重试修复
- 完整的闭环验证流程

### 🎨 现代化界面
- 黑白极简风格设计
- 实时进度可视化
- 中英双语支持
- 响应式布局

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
cd web && pip install -r requirements.txt
```

### 2. 配置 API Key

创建 `.env` 文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件：
```env
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4
```

### 3. 启动服务

```bash
python web/app.py
```

访问 http://127.0.0.1:5000

## 使用方式

### Web 界面
1. 在输入框中描述你的需求
2. 点击「执行流水线」按钮
3. 观察实时进度
4. 查看生成的代码和测试结果

### 命令行
```bash
# 交互模式
python main.py -i

# 直接运行
python main.py -r "创建一个待办事项管理器"
```

## 项目结构

```
mimodemo/
├── agents/                # Agent 模块
│   ├── base_agent.py     # Agent 基类
│   ├── requirement_agent.py
│   ├── architecture_agent.py
│   ├── code_agent.py
│   ├── review_agent.py
│   └── test_agent.py
├── core/                  # 核心模块
│   ├── context.py        # 任务上下文
│   └── orchestrator.py   # Agent 调度器
├── web/                   # Web 界面
│   ├── app.py            # Flask 后端
│   └── index.html        # 前端界面
├── config/               # 配置
├── examples/             # 示例
├── main.py               # CLI 入口
└── requirements.txt      # 依赖
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/run` | POST | 启动新任务 |
| `/api/status/{task_id}` | GET | 获取任务状态 |
| `/api/result/{task_id}` | GET | 获取任务结果 |
| `/api/tasks` | GET | 获取任务列表 |
| `/api/task/{task_id}` | GET | 获取任务详情 |
| `/api/delete/{task_id}` | GET | 删除任务 |
| `/api/stream/{task_id}` | GET | 流式进度更新 |
| `/api/health` | GET | 健康检查 |

## 技术栈

- **后端**: Python 3.10+, Flask 3.x
- **前端**: HTML5, CSS3, JavaScript (ES6+)
- **AI**: OpenAI API, GPT-4
- **数据库**: 内存存储（可扩展为 Redis/PostgreSQL）

## 许可证

MIT License

## 注意事项

1. **API Key 安全**: 不要将 `.env` 文件提交到代码仓库
2. **Token 消耗**: 每个任务消耗约 5k-20k Token，请合理使用
3. **模型选择**: 建议使用 GPT-4 以获得更好的代码质量
4. **网络环境**: 需要能够访问 OpenAI API
