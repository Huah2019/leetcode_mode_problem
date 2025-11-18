"""
Core system for automated problem testing
核心系统 - 自动化测试主程序
"""

import os
import sys
import importlib.util
from pathlib import Path
from typing import Dict, Optional

from .base import ProblemDefinition
from .excel_handler import ExcelHandler
from .test_runner import TestRunner


class ProblemSystem:
    """问题系统 - 负责协调所有流程"""
    
    def __init__(self, problem_dir: str):
        """
        初始化系统
        
        Args:
            problem_dir: 问题目录路径
        """
        self.problem_dir = Path(problem_dir).resolve()
        if not self.problem_dir.exists():
            raise FileNotFoundError(f"Problem directory not found: {problem_dir}")
        
        self.problem = None
        self.metadata = None
        self.excel_handler = ExcelHandler()
        
        # 加载问题定义
        self._load_problem()
    
    def _load_problem(self):
        """从问题目录加载问题定义"""
        problem_file = self.problem_dir / "problem.py"
        
        if not problem_file.exists():
            raise FileNotFoundError(f"problem.py not found in {self.problem_dir}")
        
        # 动态导入问题模块
        spec = importlib.util.spec_from_file_location("problem_module", problem_file)
        problem_module = importlib.util.module_from_spec(spec)
        
        # 添加问题目录到sys.path以支持相对导入
        sys.path.insert(0, str(self.problem_dir))
        
        try:
            spec.loader.exec_module(problem_module)
        finally:
            sys.path.pop(0)
        
        # 查找ProblemDefinition的子类
        problem_class = None
        for name in dir(problem_module):
            obj = getattr(problem_module, name)
            if (isinstance(obj, type) and 
                issubclass(obj, ProblemDefinition) and 
                obj != ProblemDefinition):
                problem_class = obj
                break
        
        if not problem_class:
            raise ValueError(f"No ProblemDefinition subclass found in {problem_file}")
        
        # 实例化问题
        self.problem = problem_class()
        self.metadata = self.problem.get_metadata()
        
        print(f"✓ Loaded problem: {self.metadata['name']}")
        print(f"  Function: {self.metadata['function_name']}")
        print(f"  Parameters: {', '.join([p[0] for p in self.metadata['parameters']])}")
        print(f"  Test count: {self.metadata['test_count']}")
    
    def _resolve_solution_paths(self) -> Dict[str, str]:
        """解析solution文件的绝对路径"""
        solutions = {}
        
        for lang, relative_path in self.metadata['solutions'].items():
            abs_path = self.problem_dir / relative_path
            if abs_path.exists():
                solutions[lang] = str(abs_path)
        
        return solutions
    
    def generate_data(self) -> str:
        """
        生成测试数据
        
        Returns:
            生成的Excel文件路径
        """
        print("\n" + "="*60)
        print("Generating Test Data")
        print("="*60)
        
        # 生成判断用例
        judge_cases = self.problem.generate_judge_cases()
        
        # 确定输出文件路径
        excel_file = self.problem_dir / self.metadata['output_excel']
        
        # 导出到Excel
        self.excel_handler.export_to_excel(
            metadata=self.metadata,
            judge_cases=judge_cases,
            output_file=str(excel_file)
        )
        
        print(f"\n✓ Test data generated: {excel_file}")
        print(f"  - Leading cases: {len(self.metadata['leading_cases'])}")
        print(f"  - Judge cases: {len(judge_cases)}")
        
        return str(excel_file)
    
    def run_tests(self, excel_file: Optional[str] = None):
        """
        运行测试
        
        Args:
            excel_file: Excel文件路径（如果为None则使用默认路径）
        """
        if excel_file is None:
            excel_file = self.problem_dir / self.metadata['output_excel']
        
        if not os.path.exists(excel_file):
            raise FileNotFoundError(f"Excel file not found: {excel_file}")
        
        # 解析solution文件路径
        solutions = self._resolve_solution_paths()
        
        if not solutions:
            print("\n⚠ No solution files found!")
            print("  Expected files:")
            for lang, path in self.metadata['solutions'].items():
                print(f"    {lang}: {path}")
            return
        
        print("\n" + "="*60)
        print("Detected Solutions")
        print("="*60)
        for lang, path in solutions.items():
            print(f"  {lang.upper()}: {os.path.basename(path)}")
        
        # 运行测试
        runner = TestRunner(excel_file)
        results = runner.run_all(solutions)
        
        # 显示摘要
        self._print_summary(results)
    
    def _print_summary(self, results: Dict):
        """打印测试摘要"""
        print("\n" + "="*60)
        print("Summary")
        print("="*60)
        
        for lang, result in results.items():
            if result['failed'] == 0:
                status = "✓ ALL PASSED"
            else:
                status = f"✗ {result['failed']} FAILED"
            
            print(f"{lang:10s}: {status} ({result['passed']}/{result['total']} passed, {result['total_time']:.3f}s)")
        
        print("="*60)
    
    def run_complete_workflow(self):
        """运行完整工作流：生成数据 + 运行测试"""
        # 生成数据
        excel_file = self.generate_data()
        
        # 运行测试
        self.run_tests(excel_file)

