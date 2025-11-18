"""
Best Taker Problem
最优交易价格问题
"""

import random
import sys
import time
from pathlib import Path

# 添加系统路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from leetcode_system import ProblemDefinition

# 导入solution用于生成答案
from solution import Solution


class BestTakerProblem(ProblemDefinition):
    """
    Best Taker问题定义
    
    所有配置都在这个类中设置
    """
    
    def __init__(self):
        # 设置随机种子为当前时间戳
        random.seed(int(time.time()))
        super().__init__()
    
    # ============ 问题配置 ============
    
    # 问题名称
    name = "best_taker"
    
    # Solution文件（相对于当前目录）
    solutions = {
        'cpp': 'solution.cpp',
        'python': 'solution.py',
        'java': 'Solution.java'
    }
    
    # 测试配置
    test_count = 10          # 生成10个判断用例
    timeout = 1.0            # 每个测试1秒超时
    output_excel = "test_cases.xlsx"  # 输出文件名
    
    # ============ 问题定义 ============
    
    def setup(self):
        """定义问题结构"""
        # 设置函数名和返回类型
        self.set_function("best_taker", "int")
        
        # 添加参数
        self.add_param("BID", "vector<int>")
        self.add_param("ASK", "vector<int>")
        
        # 添加前导用例（示例）
        self.add_leading_case(
            [[100, 80, 120, 1000], [110, 90, 120]],
            110
        )
        self.add_leading_case(
            [[100, 200], [10000, 10000, 10000, 10000, 10000]],
            201
        )
        self.add_leading_case(
            [[80, 120], [100, 100, 100]],
            100
        )
    
    def generate_test_case(self):
        """生成随机测试用例"""
        # 定义不同规格的数据范围
        test_specs = [
            # (bid_size_range, ask_size_range, value_range, description)
            ((1, 1), (1, 1), (1, 100), "极小规模-单元素"),
            ((1, 5), (1, 5), (1, 100), "小规模-边界测试"),
            ((5, 20), (5, 20), (1, 1000), "中小规模"),
            ((20, 50), (20, 50), (1, 5000), "中等规模"),
            ((50, 100), (50, 100), (1, 10000), "大规模"),
            ((1, 100), (1, 1), (1, 10000), "不对称-BID多"),
            ((1, 1), (1, 100), (1, 10000), "不对称-ASK多"),
            ((10, 30), (10, 30), (1, 10), "小值域"),
            ((10, 30), (10, 30), (5000, 10000), "大值域"),
        ]
        
        # 随机选择一种规格
        spec = random.choice(test_specs)
        bid_size_range, ask_size_range, value_range, _ = spec
        
        # 生成随机输入
        bid_size = random.randint(*bid_size_range)
        ask_size = random.randint(*ask_size_range)
        
        BID = [random.randint(*value_range) for _ in range(bid_size)]
        ASK = [random.randint(*value_range) for _ in range(ask_size)]
        
        # 使用solution.py中的方法计算期望输出
        sol = Solution()
        expected = sol.best_taker(BID, ASK)
        
        return ([BID, ASK], expected)


# 测试问题定义
if __name__ == "__main__":
    problem = BestTakerProblem()
    metadata = problem.get_metadata()
    
    print("问题配置:")
    print(f"  名称: {metadata['name']}")
    print(f"  函数: {metadata['function_name']}")
    print(f"  参数: {[p[0] for p in metadata['parameters']]}")
    print(f"  返回类型: {metadata['return_type']}")
    print(f"  前导用例: {len(metadata['leading_cases'])}")
    print(f"  测试数量: {metadata['test_count']}")
    print(f"  超时时间: {metadata['timeout']}s")
    print(f"  输出文件: {metadata['output_excel']}")
    
    print("\nSolution文件配置:")
    for lang, path in metadata['solutions'].items():
        print(f"  {lang}: {path}")
    
    print("\n生成测试用例示例:")
    for i in range(3):
        inputs, expected = problem.generate_test_case()
        print(f"  用例 {i+1}: BID size={len(inputs[0])}, ASK size={len(inputs[1])}, Expected={expected}")

