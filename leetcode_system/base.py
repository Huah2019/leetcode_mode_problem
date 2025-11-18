"""
Base class for problem definition
问题定义基类 - 用户需要继承这个类
"""

from abc import ABC, abstractmethod
from typing import List, Any, Tuple, Dict, Optional


class ProblemDefinition(ABC):
    """
    问题定义基类
    
    用户需要在problem.py中继承这个类，并设置所有配置
    """
    
    # ============ 用户需要设置的配置 ============
    
    # 问题名称（用于输出文件命名）
    name: str = "problem"
    
    # Solution文件配置（相对于问题目录的路径）
    solutions: Dict[str, str] = {
        'cpp': 'solution.cpp',
        'python': 'solution.py',
        'java': 'Solution.java'
    }
    
    # 测试配置
    test_count: int = 10        # 生成的判断用例数量
    timeout: float = 1.0         # 超时时间（秒）
    output_excel: str = None     # 输出Excel文件名（None则自动生成）
    
    # ============ 构造函数 ============
    
    def __init__(self):
        self.function_name = None
        self.parameters = []      # [(name, type)]
        self.return_type = None
        self.leading_cases = []
        
        # 调用setup让子类配置
        self.setup()
        
        # 验证配置
        self._validate()
    
    # ============ 用户必须实现的方法 ============
    
    @abstractmethod
    def setup(self):
        """
        定义问题结构（用户必须实现）
        
        在这里调用：
        - self.set_function(name, return_type)
        - self.add_param(name, type)
        - self.add_leading_case(inputs, expected)
        """
        pass
    
    @abstractmethod
    def generate_test_case(self) -> Tuple[List[Any], Any]:
        """
        生成一个随机测试用例（用户必须实现）
        
        Returns:
            (inputs, expected_output)
            inputs: 输入参数列表
            expected_output: 期望输出
        """
        pass
    
    # ============ 辅助方法 ============
    
    def set_function(self, name: str, return_type: str):
        """设置函数名和返回类型"""
        self.function_name = name
        self.return_type = return_type
    
    def add_param(self, name: str, param_type: str):
        """添加一个参数"""
        self.parameters.append((name, param_type))
    
    def add_leading_case(self, inputs: List[Any], expected: Any):
        """添加一个前导用例（示例）"""
        self.leading_cases.append({
            'inputs': inputs,
            'expected': expected
        })
    
    def set_timeout(self, seconds: float):
        """设置超时时间"""
        self.timeout = seconds
    
    # ============ 内部方法 ============
    
    def _validate(self):
        """验证配置是否完整"""
        if not self.function_name:
            raise ValueError("Must call set_function() in setup()")
        if not self.parameters:
            raise ValueError("Must call add_param() at least once in setup()")
        if not self.return_type:
            raise ValueError("Must set return_type in setup()")
    
    def get_metadata(self) -> Dict:
        """获取问题元数据"""
        return {
            'name': self.name,
            'function_name': self.function_name,
            'parameters': self.parameters,
            'return_type': self.return_type,
            'timeout': self.timeout,
            'leading_cases': self.leading_cases,
            'test_count': self.test_count,
            'solutions': self.solutions,
            'output_excel': self.output_excel or f'{self.name}_test_cases.xlsx'
        }
    
    def generate_judge_cases(self, count: int = None) -> List[Dict]:
        """生成指定数量的判断用例"""
        count = count or self.test_count
        cases = []
        for _ in range(count):
            inputs, expected = self.generate_test_case()
            cases.append({
                'inputs': inputs,
                'expected': expected
            })
        return cases

