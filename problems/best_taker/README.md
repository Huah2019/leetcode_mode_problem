# Best Taker Problem

## 问题描述

给定买入价格列表 BID 和卖出价格列表 ASK，找到最优的交易价格，使得买家数量大于卖家数量。

## 文件说明

- `problem.py` - 问题定义，包含所有配置
- `solution.cpp` - C++ solution
- `solution.py` - Python solution
- `solution.java` - Java solution

## 运行测试

```bash
# 从项目根目录运行
python run.py problems/best_taker

# 只生成测试数据
python run.py problems/best_taker --generate-only

# 只运行测试
python run.py problems/best_taker --test-only
```

## 配置说明

在 `problem.py` 中，所有配置都在类属性中设置：

```python
class BestTakerProblem(ProblemDefinition):
    # 问题名称
    name = "best_taker"
    
    # Solution文件
    solutions = {
        'cpp': 'solution.cpp',
        'python': 'solution.py',
        'java': 'solution.java'
    }
    
    # 测试配置
    test_count = 10              # 生成10个测试用例
    timeout = 1.0                # 1秒超时
    output_excel = "test_cases.xlsx"  # 输出文件名
```

无需手动指定任何路径，系统自动处理！

