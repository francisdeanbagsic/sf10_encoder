"""
Test script to simulate the export process and see debug output
"""
from database.db_manager import DatabaseManager
from utils.exporter import ExcelExporter
import os

# Initialize databases
db = DatabaseManager()
db.connect()

# Get a student with grad_completion_date
student_row = db.execute_query("""
    SELECT * FROM students WHERE grad_completion_date IS NOT NULL LIMIT 1
""")

if not student_row:
    print("No students found with grad_completion_date")
    db.connection.close()
    exit(1)

student_data = student_row[0]
print("Test: Simulating export for student:")
print(f"  LRN: {student_data.get('lrn')}")
print(f"  Name: {student_data.get('first_name')} {student_data.get('last_name')}")
print(f"  grad_completion_date: {student_data.get('grad_completion_date')}")
print()

# Prepare export
template = os.path.join("assets", "template.xlsx")
output = f"test_export_{student_data.get('lrn')}.xlsx"

try:
    exporter = ExcelExporter(template, db_manager=db)
    exporter.export_student_sf10(student_data, output, lrn=student_data.get('lrn'))
    print(f"\nExport succeeded! File: {output}")
    
    # Verify the cell was written
    from openpyxl import load_workbook
    wb_check = load_workbook(output)
    ws_check = wb_check['FRONT']
    cell_value = ws_check['P14'].value
    print(f"Verification: Cell P14 contains: {cell_value}")
    
except Exception as e:
    print(f"Export failed: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.connection.close()
