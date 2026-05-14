"""
Test direct write to P14 to verify openpyxl can write to merged cells
"""
from openpyxl import load_workbook

wb = load_workbook('assets/template.xlsx')
ws = wb['FRONT']

print("Before write:")
print(f"  P14 value: {ws['P14'].value}")

# Try direct write
ws['P14'] = "TEST_DATE_2024-01-15"

print("\nAfter direct write:")
print(f"  P14 value in memory: {ws['P14'].value}")

# Save to test file
test_output = "test_write_p14.xlsx"
wb.save(test_output)
print(f"\nSaved to {test_output}")

# Verify by reloading
wb2 = load_workbook(test_output)
ws2 = wb2['FRONT']
print(f"\nAfter reload:")
print(f"  P14 value: {ws2['P14'].value}")

print("\nTest complete!")
