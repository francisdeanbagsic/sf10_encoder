from openpyxl import load_workbook

wb = load_workbook('assets/template.xlsx')
ws_front = wb['FRONT']

# Check P14
print(f"Cell P14 value: {ws_front['P14'].value}")

# Check merged cell ranges
print(f"\nMerged cell ranges around row 13-15:")
for merged_range in ws_front.merged_cells.ranges:
    range_str = str(merged_range)
    if any(col in range_str for col in ['O', 'P', 'Q', 'R']) and any(num in range_str for num in ['13', '14', '15']):
        print(f"  {merged_range}")

# Check nearby cells to see what the structure is
print(f"\nCells around P14:")
for col in ['O', 'P', 'Q', 'R']:
    cell = ws_front[f'{col}14']
    print(f"  {col}14: value='{cell.value}'")

