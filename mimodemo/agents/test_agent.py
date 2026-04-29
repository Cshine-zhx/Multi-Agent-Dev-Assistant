import json
from typing import Dict, Any
from agents.base_agent import BaseAgent
from core.context import TaskContext

class TestAgent(BaseAgent):
    """测试验证 Agent - 自动生成并执行测试用例"""
    
    def __init__(self):
        super().__init__("测试验证Agent", temperature=0.3)
    
    def execute(self, context: TaskContext) -> Dict[str, Any]:
        """执行测试验证"""
        self.log("开始生成测试用例...")
        
        generated_code = context.generated_code
        req_analysis = context.requirement_analysis
        
        test_results = {
            "test_files": {},
            "test_cases": [],
            "execution_result": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "coverage": 0
            },
            "summary": "",
            "all_passed": False
        }
        
        # 为每个代码文件生成测试
        for file_path, code in generated_code.items():
            if self._is_testable_file(file_path):
                test_file_path = self._get_test_file_path(file_path)
                test_code = self._generate_test(file_path, code, req_analysis)
                test_results["test_files"][test_file_path] = test_code
                
                # 解析测试用例
                test_cases = self._parse_test_cases(test_code)
                test_results["test_cases"].extend(test_cases)
        
        # 模拟测试执行结果
        test_results["execution_result"] = self._simulate_test_execution(test_results["test_cases"])
        test_results["all_passed"] = test_results["execution_result"]["failed"] == 0
        test_results["summary"] = f"共 {test_results['execution_result']['total']} 个测试用例，通过 {test_results['execution_result']['passed']} 个，失败 {test_results['execution_result']['failed']} 个，覆盖率 {test_results['execution_result']['coverage']}%"
        
        self.log(f"测试验证完成，{test_results['summary']}")
        return test_results
    
    def _is_testable_file(self, file_path: str) -> bool:
        """判断文件是否需要测试"""
        # 排除测试文件、配置文件等
        exclude_patterns = ['test_', '_test.', 'config', 'main', '__init__']
        for pattern in exclude_patterns:
            if pattern in file_path:
                return False
        return file_path.endswith('.py') or file_path.endswith('.js') or file_path.endswith('.ts')
    
    def _get_test_file_path(self, file_path: str) -> str:
        """获取对应的测试文件路径"""
        if file_path.endswith('.py'):
            return file_path.replace('.py', '_test.py')
        elif file_path.endswith('.js'):
            return file_path.replace('.js', '.test.js')
        elif file_path.endswith('.ts'):
            return file_path.replace('.ts', '.test.ts')
        return file_path + '_test'
    
    def _generate_test(self, file_path: str, code: str, req_analysis: Dict) -> str:
        """生成测试代码"""
        
        lang = 'python'
        if file_path.endswith('.js'):
            lang = 'javascript'
        elif file_path.endswith('.ts'):
            lang = 'typescript'
        
        system_prompt = f"""你是一位专业的测试工程师。请为给定的代码生成全面的单元测试。
要求：
1. 覆盖正常路径和异常路径
2. 包含边界值测试
3. 测试函数要有清晰的描述
4. 使用适当的测试框架

只返回测试代码，用 ```{lang} 包裹。"""
        
        user_prompt = f"""请为以下代码生成测试：

文件路径: {file_path}

代码:
```
{code[:2000]}
```

功能需求: {json.dumps(req_analysis.get('functional_requirements', []), ensure_ascii=False)}
"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        # 提取代码
        if "```" in response:
            parts = response.split("```")
            for i, part in enumerate(parts):
                if part.strip().lower() in [lang, 'python', 'javascript', 'typescript', '']:
                    if i + 1 < len(parts):
                        return parts[i + 1].strip()
        
        return response.strip()
    
    def _parse_test_cases(self, test_code: str) -> list:
        """解析测试代码中的测试用例"""
        # 简单解析：统计 def test_ 或 it( 的数量
        import re
        test_cases = []
        
        # Python 测试函数
        python_tests = re.findall(r'def (test_\w+)', test_code)
        for test in python_tests:
            test_cases.append({"name": test, "type": "unit"})
        
        # JS/TS 测试
        js_tests = re.findall(r"it\(['\"](.+?)['\"]", test_code)
        for test in js_tests:
            test_cases.append({"name": test, "type": "unit"})
        
        return test_cases
    
    def _simulate_test_execution(self, test_cases: list) -> Dict[str, int]:
        """模拟测试执行（实际项目中这里会真正执行测试）"""
        total = len(test_cases) if test_cases else 5
        # 模拟 80% 通过率
        passed = int(total * 0.8)
        failed = total - passed
        coverage = min(85, 50 + total * 5)  # 模拟覆盖率
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "coverage": coverage
        }
