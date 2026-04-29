from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from openai import OpenAI
from config.settings import settings
from core.context import TaskContext

class BaseAgent(ABC):
    """Agent 基类"""
    
    def __init__(self, name: str, temperature: float = 0.7):
        self.name = name
        self.temperature = temperature
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )
    
    def call_llm(self, system_prompt: str, user_prompt: str, max_tokens: Optional[int] = None) -> str:
        """调用大语言模型"""
        try:
            response = self.client.chat.completions.create(
                model=settings.MODEL_NAME,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=max_tokens or settings.MAX_TOKENS,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"
    
    @abstractmethod
    def execute(self, context: TaskContext) -> Dict[str, Any]:
        """执行 Agent 任务，子类必须实现"""
        pass
    
    def log(self, message: str):
        """打印日志"""
        print(f"[{self.name}] {message}")
