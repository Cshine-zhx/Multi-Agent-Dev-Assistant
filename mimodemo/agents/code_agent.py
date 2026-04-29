import json
import re
from typing import Dict, Any
from agents.base_agent import BaseAgent
from core.context import TaskContext

class CodeAgent(BaseAgent):
    """代码生成 Agent - 基于上下文编写代码"""
    
    def __init__(self):
        super().__init__("代码生成Agent", temperature=0.7)
    
    def execute(self, context: TaskContext) -> Dict[str, str]:
        """执行代码生成"""
        self.log("开始生成代码...")
        
        req_analysis = context.requirement_analysis
        arch_design = context.architecture_design
        file_structure = arch_design.get("file_structure", [])
        
        generated_files = {}
        
        # 为每个文件生成代码
        for file_info in file_structure:
            file_path = file_info.get("path", "")
            description = file_info.get("description", "")
            
            if not file_path:
                continue
            
            self.log(f"生成文件: {file_path}")
            
            code = self._generate_single_file(
                file_path=file_path,
                description=description,
                req_analysis=req_analysis,
                arch_design=arch_design,
                existing_files=generated_files
            )
            
            generated_files[file_path] = code
        
        self.log(f"代码生成完成，共 {len(generated_files)} 个文件")
        return generated_files
    
    def _generate_single_file(
        self,
        file_path: str,
        description: str,
        req_analysis: Dict,
        arch_design: Dict,
        existing_files: Dict[str, str]
    ) -> str:
        """生成单个文件"""
        
        # 确定语言
        lang = self._detect_language(file_path)
        
        system_prompt = f"""你是一位专业的{lang}开发工程师。请根据需求和架构设计，编写高质量、可运行的代码。
要求：
1. 代码要完整、可运行
2. 包含必要的注释
3. 遵循最佳实践
4. 处理边界情况
5. 与其他模块正确集成

只返回代码，用 ```{lang} 包裹。"""
        
        # 构建上下文
        context_info = f"""文件路径: {file_path}
文件用途: {description}

需求摘要: {req_analysis.get('summary', '')}
功能需求: {json.dumps(req_analysis.get('functional_requirements', []), ensure_ascii=False)}

架构风格: {arch_design.get('architecture_style', '')}
模块设计: {json.dumps(arch_design.get('modules', []), ensure_ascii=False)}

已生成的文件:
"""
        for path, code in existing_files.items():
            context_info += f"\n{path}:\n{code[:500]}...\n"
        
        user_prompt = f"请生成 {file_path} 的完整代码：\n\n{context_info}"
        
        response = self.call_llm(system_prompt, user_prompt)
        
        # 提取代码
        code = self._extract_code(response, lang)
        return code
    
    def _detect_language(self, file_path: str) -> str:
        """检测编程语言"""
        ext_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.go': 'go',
            '.rs': 'rust',
            '.cpp': 'cpp',
            '.c': 'c',
            '.html': 'html',
            '.css': 'css',
            '.json': 'json',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.md': 'markdown',
        }
        
        for ext, lang in ext_map.items():
            if file_path.endswith(ext):
                return lang
        return 'python'
    
    def _extract_code(self, response: str, lang: str) -> str:
        """从响应中提取代码"""
        # 尝试提取代码块
        pattern = f"```{lang}\\s*(.*?)```"
        match = re.search(pattern, response, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # 尝试提取任意代码块
        pattern = r"```\s*(.*?)```"
        match = re.search(pattern, response, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # 返回原始响应
        return response.strip()
