"""
Test script to check what data is being retrieved for a student
"""
from database.db_manager import DatabaseManager
import os

# Initialize DB
db = DatabaseManager('sf10_app.db')

# Get a student
students = db.execute_query("""
    SELECT lrn, grad_completion_date 
    FROM students 
    LIMIT 1
""")

if students:
    stud = students[0]
    print(f"Student LRN: {stud.get('lrn')}")
    print(f"grad_completion_date value: {stud.get('grad_completion_date')}")
    print(f"grad_completion_date type: {type(stud.get('grad_completion_date'))}")
    print(f"grad_completion_date is None: {stud.get('grad_completion_date') is None}")
    print(f"grad_completion_date str: '{str(stud.get('grad_completion_date'))}'")
else:
    print("No students found")

db.close()
