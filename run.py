#!/usr/bin/env python3
"""
一键运行脚本
用户只需运行: python run.py problems/problem_name
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from leetcode_system import ProblemSystem


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='LeetCode Problem System - 一键运行',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用方法：

  1. 创建问题目录：
     problems/your_problem/
     ├── problem.py       # 问题定义（包含所有配置）
     ├── solution.cpp     # C++ solution
     ├── solution.py      # Python solution
     └── solution.java    # Java solution

  2. 运行测试：
     python run.py problems/your_problem

示例：
  # 完整工作流（生成数据+测试）
  python run.py problems/best_taker
  
  # 只生成测试数据
  python run.py problems/best_taker --generate-only
  
  # 只运行测试
  python run.py problems/best_taker --test-only
  
  # 查看问题列表
  python run.py --list
        '''
    )
    
    parser.add_argument('problem_dir', nargs='?', help='问题目录路径')
    parser.add_argument('--generate-only', action='store_true', help='只生成测试数据')
    parser.add_argument('--test-only', action='store_true', help='只运行测试')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有问题')
    
    args = parser.parse_args()
    
    # 列出所有问题
    if args.list:
        list_problems()
        return
    
    # 检查参数
    if not args.problem_dir:
        print("错误：请指定问题目录")
        parser.print_help()
        sys.exit(1)
    
    try:
        # 初始化系统
        system = ProblemSystem(args.problem_dir)
        
        # 执行工作流
        if args.test_only:
            # 只测试
            system.run_tests()
        elif args.generate_only:
            # 只生成
            system.generate_data()
        else:
            # 完整工作流
            system.run_complete_workflow()
        
        print("\n✓ All operations completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def list_problems():
    """列出所有可用的问题"""
    problems_dir = Path("problems")
    
    if not problems_dir.exists():
        print("No problems directory found.")
        return
    
    print("Available problems:")
    print("="*60)
    
    count = 0
    for item in sorted(problems_dir.iterdir()):
        if item.is_dir() and (item / "problem.py").exists():
            count += 1
            print(f"  {count}. {item.name}")
            
            # 显示可用的solution文件
            solutions = []
            if (item / "solution.cpp").exists() or (item / "solution.hpp").exists():
                solutions.append("C++")
            if (item / "solution.py").exists():
                solutions.append("Python")
            if (item / "solution.java").exists() or (item / "Solution.java").exists():
                solutions.append("Java")
            
            if solutions:
                print(f"     Solutions: {', '.join(solutions)}")
    
    print("="*60)
    
    if count == 0:
        print("No problems found.")
    else:
        print(f"\nTotal: {count} problem(s)")
        print("\nRun with: python run.py problems/<problem_name>")


if __name__ == "__main__":
    main()

