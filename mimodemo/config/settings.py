import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4000"))
    
    # Agent 配置
    AGENT_CONFIG = {
        "requirement": {"name": "需求分析Agent", "temperature": 0.3},
        "architecture": {"name": "架构设计Agent", "temperature": 0.2},
        "code": {"name": "代码生成Agent", "temperature": 0.7},
        "review": {"name": "代码审查Agent", "temperature": 0.2},
        "test": {"name": "测试验证Agent", "temperature": 0.3},
    }

settings = Settings()
