#!/usr/bin/env python3
"""
Analyze SF10 template structure to identify column positions and headers
"""

import openpyxl
from openpyxl.utils import get_column_letter

def analyze_template(template_path):
    try:
        wb = openpyxl.load_workbook(template_path)
        
        # Check all sheet names
     
        
        # Analyze FRONT sheet
        if 'FRONT' in wb.sheetnames:
            sheet = wb['FRONT']

            
            cell_count = 0
            for row in sheet.iter_rows(min_row=1, max_row=50, min_col=1, max_col=30):
                for cell in row:
                    if cell.value:
                        col_letter = get_column_letter(cell.column)
                        content = str(cell.value)[:50]  # Truncate long content
                    
                        cell_count += 1
                        if cell_count >= 100:  # Limit output
                            break
                if cell_count >= 100:
                    break
            

        # Also check other sheets
        for sheet_name in wb.sheetnames:
            if sheet_name != 'FRONT':
                sheet = wb[sheet_name]

                
    except Exception as e:
        print(f"Error analyzing template: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    template_path = r'c:\Users\FREEEZE\Desktop\sf10_app\assets\template.xlsx'
    analyze_template(template_path)
