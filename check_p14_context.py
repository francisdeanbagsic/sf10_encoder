from openpyxl import load_workbook

wb = load_workbook('assets/template.xlsx')
ws_front = wb['FRONT']

# Check cells around P14 to understand what field should go there
print("Checking surrounding cells to understand field purpose:")
print(f"Row 13 (likely header):")
for col in ['N', 'O', 'P', 'Q', 'R', 'S']:
    cell_val = ws_front[f'{col}13'].value
    print(f"  {col}13: {cell_val}")

print(f"\nRow 14 (data row):")
for col in ['N', 'O', 'P', 'Q', 'R', 'S']:
    cell_val = ws_front[f'{col}14'].value
    print(f"  {col}14: {cell_val}")

print(f"\nRow 15 (data row):")
for col in ['N', 'O', 'P', 'Q', 'R', 'S']:
    cell_val = ws_front[f'{col}15'].value
    print(f"  {col}15: {cell_val}")

# Also check merged cell information
print(f"\nMerged cells in this area:")
for merged_range in ws_front.merged_cells.ranges:
    range_str = str(merged_range)
    if any(c in range_str for c in ['N', 'O', 'P', 'Q', 'R', 'S']) and any(str(r) in range_str for r in range(13, 16)):
        print(f"  {merged_range}")
