"""
Direct database test to check grad_completion_date values
"""
from database.db_manager import DatabaseManager

db = DatabaseManager()
db.connect()

# Get all students with their grad_completion_date
students = db.execute_query("""
    SELECT lrn, first_name, last_name, grad_completion_date 
    FROM students 
    LIMIT 5
""")

print("Students with grad_completion_date:\n")
if students:
    for stud in students:
        lrn = stud.get('lrn')
        name = f"{stud.get('first_name')} {stud.get('last_name')}"
        gcd = stud.get('grad_completion_date')
        print(f"LRN: {lrn}")
        print(f"  Name: {name}")
        print(f"  grad_completion_date: {gcd}")
        print(f"  Type: {type(gcd)}")
        print(f"  Is None: {gcd is None}")
        print()
else:
    print("No students found")

db.connection.close()
