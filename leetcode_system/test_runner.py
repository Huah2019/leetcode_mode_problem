"""
LeetCode Test Runner
Supports testing C++, Python, and Java solutions
"""

import os
import sys
import subprocess
import tempfile
import time
import openpyxl
from typing import List, Any, Dict, Optional, Tuple
from abc import ABC, abstractmethod
import re


class TestCase:
    """Represents a single test case"""
    def __init__(self, inputs: List[Any], expected: Any, timeout: float = 1.0, name: str = ""):
        self.inputs = inputs
        self.expected = expected
        self.timeout = timeout
        self.name = name


class TestResult:
    """Represents the result of running a test case"""
    def __init__(self, passed: bool, actual: Any = None, error: str = "", runtime: float = 0.0):
        self.passed = passed
        self.actual = actual
        self.error = error
        self.runtime = runtime


class SolutionRunner(ABC):
    """Base class for running solutions in different languages"""
    
    def __init__(self, solution_file: str):
        self.solution_file = solution_file
        if not os.path.exists(solution_file):
            raise FileNotFoundError(f"Solution file not found: {solution_file}")
    
    @abstractmethod
    def run_test(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str) -> TestResult:
        """Run a single test case"""
        pass
    
    def run_all_tests(self, test_cases: List[TestCase], function_name: str, param_types: List[str], output_type: str) -> Dict:
        """Run all test cases and return results"""
        results = []
        passed_count = 0
        failed_count = 0
        total_time = 0.0
        
        for idx, test_case in enumerate(test_cases, 1):
            print(f"Running {test_case.name or f'Test {idx}'}...", end=" ")
            result = self.run_test(test_case, function_name, param_types, output_type)
            
            if result.passed:
                print(f"✓ PASSED ({result.runtime:.3f}s)")
                passed_count += 1
            else:
                print(f"✗ FAILED ({result.runtime:.3f}s)")
                print(f"  Expected: {test_case.expected}")
                print(f"  Got: {result.actual}")
                if result.error:
                    print(f"  Error: {result.error}")
                failed_count += 1
            
            total_time += result.runtime
            results.append(result)
        
        return {
            'results': results,
            'passed': passed_count,
            'failed': failed_count,
            'total': len(test_cases),
            'total_time': total_time
        }


class CppRunner(SolutionRunner):
    """Runner for C++ solutions"""
    
    def __init__(self, solution_file: str):
        super().__init__(solution_file)
        self.executable = None
    
    def compile(self) -> Tuple[bool, str]:
        """Compile the C++ solution"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as temp_main:
            temp_main_path = temp_main.name
            
            # Generate main.cpp that includes the solution
            with open(self.solution_file, 'r') as f:
                solution_content = f.read()
            
            temp_main.write(solution_content)
            temp_main.write("\n\nint main() { return 0; }\n")
        
        # Compile
        self.executable = temp_main_path.replace('.cpp', '')
        compile_cmd = [
            'g++', '-std=c++17', '-O2', '-o', self.executable, temp_main_path
        ]
        
        try:
            result = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            os.unlink(temp_main_path)
            
            if result.returncode != 0:
                return False, result.stderr
            return True, ""
        except Exception as e:
            return False, str(e)
    
    def run_test(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str) -> TestResult:
        """Run a single C++ test case"""
        # Compile if not already compiled
        if not self.executable:
            success, error = self.compile()
            if not success:
                return TestResult(False, None, f"Compilation error: {error}")
        
        # Create a test program
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as temp_test:
            temp_test_path = temp_test.name
            
            # Generate test code
            test_code = self._generate_test_code(test_case, function_name, param_types, output_type)
            temp_test.write(test_code)
        
        # Compile test
        test_executable = temp_test_path.replace('.cpp', '')
        compile_cmd = ['g++', '-std=c++17', '-O2', '-o', test_executable, temp_test_path]
        
        try:
            result = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=30)
            os.unlink(temp_test_path)
            
            if result.returncode != 0:
                return TestResult(False, None, f"Test compilation error: {result.stderr}")
            
            # Run test
            start_time = time.time()
            result = subprocess.run(
                [test_executable],
                capture_output=True,
                text=True,
                timeout=test_case.timeout
            )
            runtime = time.time() - start_time
            
            os.unlink(test_executable)
            
            if result.returncode != 0:
                return TestResult(False, None, f"Runtime error: {result.stderr}", runtime)
            
            # Parse output
            actual = self._parse_output(result.stdout.strip(), output_type)
            passed = (actual == test_case.expected)
            
            return TestResult(passed, actual, "", runtime)
            
        except subprocess.TimeoutExpired:
            return TestResult(False, None, "Timeout exceeded", test_case.timeout)
        except Exception as e:
            return TestResult(False, None, str(e), 0)
    
    def _generate_test_code(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str) -> str:
        """Generate C++ test code"""
        with open(self.solution_file, 'r') as f:
            solution_content = f.read()
        
        code = solution_content + "\n\n"
        code += "#include <iostream>\n"
        code += "using namespace std;\n\n"
        code += "int main() {\n"
        code += "    Solution sol;\n"
        
        # Generate input initialization
        for idx, (input_val, param_type) in enumerate(zip(test_case.inputs, param_types)):
            var_name = f"input{idx}"
            code += f"    {param_type} {var_name} = {self._format_cpp_value(input_val, param_type)};\n"
        
        # Call function
        param_names = [f"input{idx}" for idx in range(len(test_case.inputs))]
        code += f"    {output_type} result = sol.{function_name}({', '.join(param_names)});\n"
        
        # Output result
        code += "    cout << result << endl;\n"
        code += "    return 0;\n"
        code += "}\n"
        
        return code
    
    def _format_cpp_value(self, value: Any, param_type: str) -> str:
        """Format a Python value as C++ code"""
        if "vector" in param_type:
            if isinstance(value, list):
                elements = ", ".join(str(v) for v in value)
                return f"{{{elements}}}"
        return str(value)
    
    def _parse_output(self, output: str, output_type: str) -> Any:
        """Parse C++ output"""
        try:
            if "int" in output_type:
                return int(output)
            elif "double" in output_type or "float" in output_type:
                return float(output)
            elif "string" in output_type:
                return output.strip('"')
            else:
                return output
        except:
            return output
    
    def __del__(self):
        """Clean up executable"""
        if self.executable and os.path.exists(self.executable):
            try:
                os.unlink(self.executable)
            except:
                pass


class PythonRunner(SolutionRunner):
    """Runner for Python solutions"""
    
    def run_test(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str) -> TestResult:
        """Run a single Python test case"""
        try:
            # Import the solution module
            import importlib.util
            spec = importlib.util.spec_from_file_location("solution", self.solution_file)
            solution_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(solution_module)
            
            # Create solution instance
            sol = solution_module.Solution()
            method = getattr(sol, function_name)
            
            # Run test
            start_time = time.time()
            actual = method(*test_case.inputs)
            runtime = time.time() - start_time
            
            if runtime > test_case.timeout:
                return TestResult(False, actual, "Timeout exceeded", runtime)
            
            passed = (actual == test_case.expected)
            return TestResult(passed, actual, "", runtime)
            
        except AttributeError as e:
            return TestResult(False, None, f"Method not found: {e}", 0)
        except Exception as e:
            return TestResult(False, None, f"Runtime error: {e}", 0)


class JavaRunner(SolutionRunner):
    """Runner for Java solutions"""
    
    def __init__(self, solution_file: str):
        super().__init__(solution_file)
        self.class_name = None
        self.compiled = False
    
    def compile(self) -> Tuple[bool, str]:
        """Compile the Java solution"""
        compile_cmd = ['javac', self.solution_file]
        
        try:
            result = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return False, result.stderr
            
            # Extract class name
            with open(self.solution_file, 'r') as f:
                content = f.read()
                match = re.search(r'class\s+(\w+)', content)
                if match:
                    self.class_name = match.group(1)
            
            self.compiled = True
            return True, ""
        except Exception as e:
            return False, str(e)
    
    def run_test(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str) -> TestResult:
        """Run a single Java test case"""
        if not self.compiled:
            success, error = self.compile()
            if not success:
                return TestResult(False, None, f"Compilation error: {error}")
        
        # Get the directory of the solution file
        solution_dir = os.path.dirname(os.path.abspath(self.solution_file))
        
        # Create a test runner Java file in the same directory as Solution
        with tempfile.NamedTemporaryFile(mode='w', suffix='.java', delete=False, dir=solution_dir) as temp_test:
            test_file = temp_test.name
            test_class = os.path.basename(test_file).replace('.java', '')
            
            test_code = self._generate_test_code(test_case, function_name, param_types, output_type, test_class)
            temp_test.write(test_code)
        
        try:
            # Compile test in the solution directory
            compile_cmd = ['javac', '-cp', solution_dir, test_file]
            result = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=30, cwd=solution_dir)
            
            if result.returncode != 0:
                os.unlink(test_file)
                return TestResult(False, None, f"Test compilation error: {result.stderr}")
            
            # Run test
            start_time = time.time()
            result = subprocess.run(
                ['java', '-cp', solution_dir, test_class],
                capture_output=True,
                text=True,
                timeout=test_case.timeout,
                cwd=solution_dir
            )
            runtime = time.time() - start_time
            
            # Clean up
            os.unlink(test_file)
            class_file = test_file.replace('.java', '.class')
            if os.path.exists(class_file):
                os.unlink(class_file)
            
            if result.returncode != 0:
                return TestResult(False, None, f"Runtime error: {result.stderr}", runtime)
            
            # Parse output
            actual = self._parse_output(result.stdout.strip(), output_type)
            passed = (actual == test_case.expected)
            
            return TestResult(passed, actual, "", runtime)
            
        except subprocess.TimeoutExpired:
            return TestResult(False, None, "Timeout exceeded", test_case.timeout)
        except Exception as e:
            return TestResult(False, None, str(e), 0)
    
    def _generate_test_code(self, test_case: TestCase, function_name: str, param_types: List[str], output_type: str, test_class: str) -> str:
        """Generate Java test code"""
        code = f"public class {test_class} {{\n"
        code += "    public static void main(String[] args) {\n"
        code += f"        {self.class_name} sol = new {self.class_name}();\n"
        
        # Generate input initialization
        for idx, (input_val, param_type) in enumerate(zip(test_case.inputs, param_types)):
            var_name = f"input{idx}"
            java_type = self._convert_type_to_java(param_type)
            java_value = self._format_java_value(input_val, param_type)
            code += f"        {java_type} {var_name} = {java_value};\n"
        
        # Call function
        param_names = [f"input{idx}" for idx in range(len(test_case.inputs))]
        java_output_type = self._convert_type_to_java(output_type)
        code += f"        {java_output_type} result = sol.{function_name}({', '.join(param_names)});\n"
        
        # Output result
        code += "        System.out.println(result);\n"
        code += "    }\n"
        code += "}\n"
        
        return code
    
    def _convert_type_to_java(self, cpp_type: str) -> str:
        """Convert C++ type to Java type"""
        if "vector<int>" in cpp_type:
            return "int[]"
        elif "vector<double>" in cpp_type:
            return "double[]"
        elif "vector<string>" in cpp_type:
            return "String[]"
        elif "string" in cpp_type:
            return "String"
        return cpp_type
    
    def _format_java_value(self, value: Any, param_type: str) -> str:
        """Format a Python value as Java code"""
        if "vector" in param_type and isinstance(value, list):
            elements = ", ".join(str(v) for v in value)
            return f"new int[]{{{elements}}}"
        elif isinstance(value, str):
            return f'"{value}"'
        return str(value)
    
    def _parse_output(self, output: str, output_type: str) -> Any:
        """Parse Java output"""
        try:
            if "int" in output_type:
                return int(output)
            elif "double" in output_type or "float" in output_type:
                return float(output)
            else:
                return output
        except:
            return output


class TestLoader:
    """Load test cases from Excel file"""
    
    @staticmethod
    def load_from_excel(excel_file: str) -> Dict:
        """Load test cases from Excel file"""
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active
        
        # Parse metadata
        param_names = []
        param_types = []
        function_name = None
        output_type = None
        default_timeout = 1.0
        
        # Find the number of columns with data in row 1
        num_cols = 0
        for col in range(1, 100):  # Max 100 columns
            if ws.cell(row=1, column=col).value is not None:
                num_cols = col
            else:
                break
        
        # Row 2: Parameter names (all except last 2 columns are parameters)
        for col in range(1, num_cols - 1):
            cell_value = ws.cell(row=2, column=col).value
            if cell_value:
                param_names.append(cell_value)
        
        # Function name is in second-to-last column
        function_name = ws.cell(row=2, column=num_cols - 1).value
        
        # Timeout value is in last column
        timeout_val = ws.cell(row=2, column=num_cols).value
        if timeout_val:
            try:
                default_timeout = float(timeout_val)
            except:
                pass
        
        # Row 3: Types
        for col in range(1, num_cols - 1):
            cell_value = ws.cell(row=3, column=col).value
            if cell_value:
                param_types.append(cell_value)
        
        # Output type is in second-to-last column
        output_type = ws.cell(row=3, column=num_cols - 1).value
        
        # Load test cases
        test_cases = []
        for row in range(4, ws.max_row + 1):
            # Parse inputs
            inputs = []
            has_data = False
            for col in range(1, len(param_names) + 1):
                cell_value = ws.cell(row=row, column=col).value
                if cell_value is not None and cell_value != "":
                    has_data = True
                    parsed_value = TestLoader._parse_value(str(cell_value), param_types[col-1])
                    inputs.append(parsed_value)
                else:
                    break
            
            if not has_data or len(inputs) != len(param_names):
                continue
            
            # Parse expected output (second-to-last column)
            expected_cell = ws.cell(row=row, column=num_cols - 1).value
            if expected_cell is None or expected_cell == "":
                continue
            expected = TestLoader._parse_value(str(expected_cell), output_type)
            
            # Parse timeout (last column)
            timeout_cell = ws.cell(row=row, column=num_cols).value
            timeout = default_timeout
            if timeout_cell:
                try:
                    timeout = float(timeout_cell)
                except:
                    pass
            
            # Generate case name
            case_name = f"Test {row - 3}"
            
            test_cases.append(TestCase(inputs, expected, timeout, case_name))
        
        return {
            'function_name': function_name,
            'param_names': param_names,
            'param_types': param_types,
            'output_type': output_type,
            'test_cases': test_cases
        }
    
    @staticmethod
    def _parse_value(value_str: str, value_type: str) -> Any:
        """Parse a string value according to its type"""
        value_str = value_str.strip()
        
        if "vector" in value_type or "list" in value_type or value_str.startswith('['):
            # Parse array/list
            value_str = value_str.strip('[]')
            if not value_str:
                return []
            elements = [x.strip() for x in value_str.split(',')]
            
            if "int" in value_type:
                return [int(x) for x in elements]
            elif "double" in value_type or "float" in value_type:
                return [float(x) for x in elements]
            else:
                return elements
        elif "int" in value_type:
            return int(value_str)
        elif "double" in value_type or "float" in value_type:
            return float(value_str)
        elif "string" in value_type:
            return value_str.strip('"')
        else:
            try:
                return int(value_str)
            except:
                return value_str


class TestRunner:
    """统一的测试运行器"""
    
    def __init__(self, excel_file: str):
        """初始化测试运行器"""
        self.excel_file = excel_file
        self.test_data = None
        self._load_test_data()
    
    def _load_test_data(self):
        """加载测试数据"""
        print("\n" + "="*60)
        print("Loading Test Cases")
        print("="*60)
        
        self.test_data = TestLoader.load_from_excel(self.excel_file)
        
        print(f"Loaded {len(self.test_data['test_cases'])} test cases")
        print(f"Function: {self.test_data['function_name']}")
        print(f"Parameters: {', '.join(self.test_data['param_names'])}")
        print(f"Output type: {self.test_data['output_type']}")
    
    def run_all(self, solutions: Dict[str, str]) -> Dict:
        """
        运行所有solution的测试
        
        Args:
            solutions: {language: filepath} 字典
        
        Returns:
            测试结果字典
        """
        all_results = {}
        
        # 创建runner
        runners = []
        if 'cpp' in solutions:
            runners.append(('C++', CppRunner(solutions['cpp'])))
        if 'python' in solutions:
            runners.append(('Python', PythonRunner(solutions['python'])))
        if 'java' in solutions:
            runners.append(('Java', JavaRunner(solutions['java'])))
        
        # 运行测试
        for lang, runner in runners:
            print("\n" + "="*60)
            print(f"Testing {lang} Solution")
            print("="*60)
            
            results = runner.run_all_tests(
                self.test_data['test_cases'],
                self.test_data['function_name'],
                self.test_data['param_types'],
                self.test_data['output_type']
            )
            
            all_results[lang] = results
            
            print()
            print("-"*60)
            print(f"{lang} Results:")
            print(f"  ✓ Passed: {results['passed']}/{results['total']}")
            print(f"  ✗ Failed: {results['failed']}/{results['total']}")
            print(f"  ⏱ Total time: {results['total_time']:.3f}s")
            if results['total'] > 0:
                print(f"  ⏱ Average time: {results['total_time']/results['total']:.3f}s")
            print("-"*60)
        
        return all_results

