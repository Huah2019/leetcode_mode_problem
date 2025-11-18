# LeetCode 自动化出题系统 v2.0 🚀

> **极简·通用·自动化** - 所有配置集中在问题定义中，一键运行！

## ✨ v2.0 核心改进

- 📁 **文件组织清晰**：系统文件（`leetcode_system/`）和用户文件（`problems/`）完全分离
- 🎯 **配置集中化**：所有配置都在 `problem.py` 中，包括solution文件路径、测试数量等
- 🚀 **一键运行**：`python run.py problems/your_problem` 搞定一切
- 📦 **独立工作空间**：每个问题独立文件夹，互不干扰
- ⚡ **零手动配置**：系统自动读取所有配置，无需命令行参数

## 🎯 快速开始（60秒）

### 1. 创建问题目录

```bash
mkdir -p problems/two_sum
```

### 2. 创建问题定义（`problems/two_sum/problem.py`）

```python
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from leetcode_system import ProblemDefinition

class TwoSumProblem(ProblemDefinition):
    # ============ 所有配置都在这里 ============
    name = "two_sum"                    # 问题名称
    solutions = {                       # Solution文件（相对路径）
        'cpp': 'solution.cpp',
        'python': 'solution.py',
        'java': 'Solution.java'
    }
    test_count = 10                     # 生成10个测试用例
    timeout = 1.0                       # 1秒超时
    
    def setup(self):
        self.set_function("twoSum", "int")
        self.add_param("nums", "vector<int>")
        self.add_param("target", "int")
        self.add_leading_case([[2,7,11,15], 9], 0)
    
    def generate_test_case(self):
        nums = [random.randint(1, 100) for _ in range(10)]
        target = random.randint(1, 200)
        return ([nums, target], self._solve(nums, target))
    
    def _solve(self, nums, target):
        for i in range(len(nums)):
            for j in range(i+1, len(nums)):
                if nums[i] + nums[j] == target:
                    return i
        return -1
```

### 3. 创建Solution文件并运行

```bash
# 创建solution文件
# problems/two_sum/solution.py
# problems/two_sum/solution.cpp
# problems/two_sum/Solution.java

# 一键运行
python run.py problems/two_sum
```

**完成！**系统自动：读取配置 → 生成数据 → 检测solution → 运行测试 → 显示结果

## 📁 项目结构

```
leetcode_mode_problem/
│
├── leetcode_system/           # 系统文件（不要修改）
│   ├── __init__.py
│   ├── base.py                # 问题定义基类
│   ├── core.py                # 核心系统
│   ├── excel_handler.py       # Excel处理
│   └── test_runner.py         # 测试运行器
│
├── problems/                   # 用户工作区 ⭐
│   ├── best_taker/             # 示例问题
│   │   ├── problem.py          # 问题定义（包含所有配置）
│   │   ├── solution.cpp
│   │   ├── solution.py
│   │   ├── Solution.java
│   │   ├── test_cases.xlsx     # 自动生成
│   │   └── README.md
│   │
│   └── your_problem/           # 你的问题
│       └── ...
│
├── run.py                      # 一键运行脚本 ⭐
├── README.md                   # 本文件
└── 新版使用说明.md             # 详细文档
```

## 🎯 使用命令

```bash
# 完整工作流（生成数据+测试所有语言）
python run.py problems/your_problem

# 只生成测试数据
python run.py problems/your_problem --generate-only

# 只运行测试
python run.py problems/your_problem --test-only

# 查看所有问题
python run.py --list

# 查看帮助
python run.py --help
```

## 📖 配置说明（在 problem.py 中）

```python
class YourProblem(ProblemDefinition):
    # ============ 必需配置 ============
    name = "problem_name"           # 问题名称
    
    # Solution文件（相对于问题目录）
    solutions = {
        'cpp': 'solution.cpp',
        'python': 'solution.py',
        'java': 'Solution.java'
    }
    
    # ============ 可选配置 ============
    test_count = 10                 # 测试用例数量（默认10）
    timeout = 1.0                   # 超时时间秒（默认1.0）
    output_excel = "test.xlsx"      # 输出文件名（默认自动）
    
    # ============ 问题定义方法 ============
    def setup(self):
        # 定义函数签名和示例
        pass
    
    def generate_test_case(self):
        # 生成随机测试用例
        pass
```

**核心理念**：一次配置，到处使用。无需在命令行重复指定！

## 💡 v2.0 vs v1.0

| 特性 | v1.0 | v2.0 ⭐ |
|------|------|--------|
| **文件组织** | 所有文件混在一起 | 系统/用户文件完全分离 |
| **配置方式** | 命令行参数（10+个） | problem.py统一配置 |
| **命令复杂度** | `--count --output --cpp --python --java ...` | 只需问题目录路径 |
| **工作空间** | 共享，容易冲突 | 每个问题独立文件夹 |
| **易用性** | 中等 | 极高 ⭐ |

### 命令对比

**v1.0:**
```bash
python auto_system.py problem.py \
    --count 10 \
    --output test.xlsx \
    --cpp solution.hpp \
    --python solution.py \
    --java Solution.java
```

**v2.0:**
```bash
python run.py problems/my_problem
```

**简化率：90%！**

## 🎓 完整示例

查看 `problems/best_taker/` 获取完整示例：

```bash
# 查看问题定义
cat problems/best_taker/problem.py

# 运行示例
python run.py problems/best_taker

# 查看所有可用问题
python run.py --list
```

## 📊 运行效果

```
✓ Loaded problem: best_taker
  Function: best_taker
  Parameters: BID, ASK
  Test count: 10

============================================================
Generating Test Data
============================================================
✓ Test data generated: problems/best_taker/test_cases.xlsx
  - Leading cases: 3
  - Judge cases: 10

============================================================
Detected Solutions
============================================================
  CPP: solution.cpp
  PYTHON: solution.py
  JAVA: Solution.java

============================================================
Testing C++ Solution
============================================================
Running Test 1... ✓ PASSED (0.001s)
Running Test 2... ✓ PASSED (0.001s)
...

============================================================
Summary
============================================================
C++       : ✓ ALL PASSED (13/13 passed, 0.012s)
Python    : ✓ ALL PASSED (13/13 passed, 0.010s)
Java      : ✓ ALL PASSED (13/13 passed, 0.285s)
============================================================

✓ All operations completed successfully!
```

## 🔧 支持的数据类型

| C++类型 | Python类型 | Java类型 |
|---------|------------|----------|
| int | int | int |
| long | int | long |
| double | float | double |
| bool | bool | boolean |
| string | str | String |
| vector\<int\> | List[int] | int[] |
| vector\<string\> | List[str] | String[] |
| vector\<vector\<int\>\> | List[List[int]] | int[][] |

## 🆘 常见问题

**Q: 如何验证问题定义是否正确？**
```bash
python problems/your_problem/problem.py
```

**Q: 我只想测试一种语言怎么办？**  
A: 只创建对应语言的solution文件即可，系统自动检测。

**Q: 生成的测试数据在哪里？**  
A: `problems/your_problem/test_cases.xlsx`

**Q: 如何修改测试用例数量？**  
A: 在 `problem.py` 中修改 `test_count = 100`

**Q: 可以自定义solution文件名吗？**  
A: 可以！在 `problem.py` 的 `solutions` 字典中修改。

## 📚 详细文档

- **[新版使用说明.md](新版使用说明.md)** ⭐ 推荐阅读
- **[README_v2.md](README_v2.md)** - 完整功能文档
- **[problems/best_taker/README.md](problems/best_taker/README.md)** - 示例说明
- `run.py --help` - 命令行帮助

## 📦 安装

```bash
# 安装Python依赖
pip install openpyxl

# 或使用requirements.txt
pip install -r requirements.txt
```

**环境要求**：
- Python 3.7+
- g++ (C++测试)
- Java JDK (Java测试)

## 🎉 立即开始

```bash
# 1. 查看示例
python run.py problems/best_taker

# 2. 列出所有问题
python run.py --list

# 3. 创建你的问题
mkdir -p problems/my_problem
# 编辑 problems/my_problem/problem.py

# 4. 运行测试
python run.py problems/my_problem
```

## 🌟 核心优势

1. **极简化**：从10+个命令行参数减少到1个
2. **通用化**：所有配置都在problem.py，支持任意问题
3. **自动化**：无需手动指定任何文件路径
4. **模块化**：系统文件和用户文件完全分离
5. **扩展性**：易于添加新问题，互不干扰

## 📝 创建问题模板

```python
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from leetcode_system import ProblemDefinition

class YourProblem(ProblemDefinition):
    name = "your_problem"
    solutions = {'cpp': 'solution.cpp', 'python': 'solution.py', 'java': 'Solution.java'}
    test_count = 10
    timeout = 1.0
    
    def setup(self):
        self.set_function("functionName", "returnType")
        self.add_param("param1", "type1")
        self.add_leading_case([inputs], expected)
    
    def generate_test_case(self):
        # Generate random inputs
        # Calculate expected output
        return ([inputs], expected)
    
    def _solve(self, ...):
        # Standard solution for generating answers
        pass
```

---

**v2.0 理念**：配置集中化、文件组织化、使用简单化！

**立即体验** → `python run.py problems/best_taker` 🚀
