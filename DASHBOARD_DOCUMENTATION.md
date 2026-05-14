# Dashboard Documentation

## Overview

The enhanced dashboard provides real-time statistics and analytics for the SF10 Student Management System, including student registration counts, gender distribution, and Form 137 export tracking.

## Features

### 1. **Total Students Registered**
- Displays the total count of all students registered in the system
- Updated automatically when dashboard is loaded or refreshed

### 2. **Gender Statistics**
- **Male Students**: Count of all male students in the system
- **Female Students**: Count of all female students in the system
- Helps monitor gender distribution

### 3. **Form 137 Export Tracking**
- **Exports Today**: Shows how many Form 137 documents were exported in the current day
- **Daily Analysis**: Displays a 7-day history of Form 137 exports
  - Shows date and number of exports per day
  - Data sorted in descending order (most recent first)

## Database Changes

### New Table: `form_137_exports`
```sql
CREATE TABLE IF NOT EXISTS form_137_exports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_lrn VARCHAR(20) NOT NULL,
    export_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    export_type VARCHAR(50),
    exported_by VARCHAR(100),
    FOREIGN KEY (student_lrn) REFERENCES students(lrn) ON DELETE CASCADE,
    INDEX idx_export_date (export_date),
    INDEX idx_student_lrn (student_lrn)
);
```

## New StudentModel Methods

Added the following methods to `models/student.py`:

### `get_total_students()`
Returns the total number of registered students.

### `get_gender_stats()`
Returns a dictionary with male and female student counts:
```python
{
    'MALE': <count>,
    'FEMALE': <count>
}
```

### `get_form137_exports_today()`
Returns the number of Form 137 exports recorded for the current day.

### `get_form137_exports_by_date(days=7)`
Returns a list of dictionaries with daily export statistics for the last N days:
```python
[
    {'export_date': '2026-02-11', 'count': 5},
    {'export_date': '2026-02-10', 'count': 3},
    ...
]
```

### `record_form137_export(student_lrn, export_type='PDF', exported_by='System')`
Records a Form 137 export in the database. This method should be called whenever a student exports a Form 137.

## How to Record Form 137 Exports

In any part of your code where Form 137 is exported (e.g., in the `ExcelExporter` class):

```python
from models.student import StudentModel

# After exporting Form 137
student_model = StudentModel(db_manager)
student_model.record_form137_export(
    student_lrn=student_lrn,
    export_type='PDF',  # or 'EXCEL', 'WORD', etc.
    exported_by=username  # Current user
)
```

## Dashboard UI Components

### Statistics Cards
Four colored stat cards at the top of the dashboard:
- **Green**: Total Students Registered
- **Blue**: Male Students
- **Pink**: Female Students
- **Orange**: Form 137 Exports Today

### Daily Analysis Table
Shows a scrollable table with:
- **Date Column**: Export date (YYYY-MM-DD format)
- **Count Column**: Number of exports on that date

## Refresh Functionality

The dashboard automatically refreshes when:
1. The Dashboard page is shown through navigation
2. The "🔄 Refresh Statistics" button is clicked
3. The application loads the Dashboard frame

## Integration Examples

### Example 1: Adding export tracking to ExcelExporter

```python
# In utils/exporter.py, after successful export
def export_to_excel(self, lrn, output_path, user_name):
    # ... existing export code ...
    
    # Record export
    if self.db_manager:
        student_model = StudentModel(self.db_manager)
        student_model.record_form137_export(
            student_lrn=lrn,
            export_type='EXCEL',
            exported_by=user_name
        )
```

### Example 2: Updating from SearchView

```python
# In ui/search_view.py, when exporting for a found student
def export_student_form137(self, student_lrn):
    # ... existing export code ...
    
    # Record the export
    self.controller.db_manager.student_model.record_form137_export(
        student_lrn=student_lrn,
        export_type='PDF',
        exported_by=current_user
    )
    
    # Refresh dashboard if visible
    if hasattr(self.controller.frames['Dashboard'], 'refresh'):
        self.controller.frames['Dashboard'].refresh()
```

## Testing

Run the test script to verify all dashboard functions:

```bash
python test_dashboard.py
```

This will test:
- Total student count retrieval
- Gender statistics
- Form 137 exports today
- Form 137 exports by date
- Database write operations

## Performance Notes

- Statistics are calculated on-demand when refresh is called
- The 7-day analysis is indexed by date for optimal performance
- Consider caching results if the student database grows very large

## Future Enhancements

Potential improvements:
- Chart visualization of export trends
- Export filter by date range
- Export filter by strand or section
- Monthly/yearly statistics
- User activity tracking
- Success/failure rates for exports
