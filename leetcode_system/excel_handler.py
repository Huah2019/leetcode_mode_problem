"""
Excel file handler
Excel文件处理器
"""

from typing import Dict, List, Any
import openpyxl
from openpyxl import Workbook


class ExcelHandler:
    """处理Excel文件的导入导出"""
    
    def export_to_excel(self, metadata: Dict, judge_cases: List[Dict], output_file: str):
        """导出测试用例到Excel"""
        wb = Workbook()
        ws = wb.active
        
        params = metadata['parameters']
        num_params = len(params)
        
        # Row 1: Headers
        for i in range(num_params):
            ws.cell(row=1, column=i+1, value=f"输入{i+1}")
        ws.cell(row=1, column=num_params+1, value="答案")
        ws.cell(row=1, column=num_params+2, value="超时时间")
        
        # Row 2: Parameter names
        for i, (param_name, _) in enumerate(params):
            ws.cell(row=2, column=i+1, value=param_name)
        ws.cell(row=2, column=num_params+1, value=metadata['function_name'])
        ws.cell(row=2, column=num_params+2, value=metadata['timeout'])
        
        # Row 3: Types
        for i, (_, param_type) in enumerate(params):
            ws.cell(row=3, column=i+1, value=param_type)
        ws.cell(row=3, column=num_params+1, value=metadata['return_type'])
        ws.cell(row=3, column=num_params+2, value=metadata['timeout'])
        
        # Leading cases
        current_row = 4
        for idx, case in enumerate(metadata['leading_cases'], 1):
            for col, (input_val, (_, param_type)) in enumerate(zip(case['inputs'], params), 1):
                ws.cell(row=current_row, column=col, value=self._format_value(input_val, param_type))
            ws.cell(row=current_row, column=num_params+1, 
                   value=self._format_value(case['expected'], metadata['return_type']))
            ws.cell(row=current_row, column=num_params+2, value=metadata['timeout'])
            current_row += 1
        
        # Judge cases
        for idx, case in enumerate(judge_cases, 1):
            for col, (input_val, (_, param_type)) in enumerate(zip(case['inputs'], params), 1):
                ws.cell(row=current_row, column=col, value=self._format_value(input_val, param_type))
            ws.cell(row=current_row, column=num_params+1, 
                   value=self._format_value(case['expected'], metadata['return_type']))
            ws.cell(row=current_row, column=num_params+2, value=metadata['timeout'])
            current_row += 1
        
        # Adjust column widths
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if cell.value and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
        
        wb.save(output_file)
    
    def _format_value(self, value: Any, value_type: str) -> str:
        """格式化值用于Excel"""
        if value is None:
            return ""
        if "vector" in value_type or isinstance(value, list):
            return str(value).replace(" ", "")
        elif "string" in value_type and isinstance(value, str):
            return f'"{value}"'
        else:
            return str(value)

