# utils/exporter.py
import openpyxl

class ExcelExporter:
    def __init__(self, template_path, db_manager=None):
        self.template_path = template_path
        self.db_manager = db_manager

        # CRITICAL: Use ONLY the TOP-LEFT cell of each merged region!
        # Replace these with the REAL coordinates from your template
        self.field_cells = {
            'last_name':    'F8',     # ← Change if needed (check Name Box!)
            'first_name':   'Y8',
            'middle_name':  'AZ8',
            'lrn':          'C9',
            'birth_date':   'AA9',
            'sex':          'AN9',
            'shs_admission_date': 'BH9',
            #elig
            'hs_completer':             'A13',
            'hs_gen_ave':               'N13',
            'jhs_completer':            'S13',
            'jhs_gen_ave':              'AH13',
            'grad_completion_date':     'P14',
            'prev_school_name':         'Z14',
            'prev_school_address':      'AW14',
            'pept_passer':              'A16',
            'pept_rating':              'K16',
            'als_passer':               'S16',
            'als_rating':               'AC16',
            'others_specify':           'AP16',
            'exam_assessment_date':     'P17',
            'clc_name_address':         'AN17',
            'awards_honors':            'I91',
            
            # Scholastic Records - Grade 11 Semester 1
            'g11_s1_grade_level':       'AS23',  # Grade Level - CONFIGURE THIS
            'g11_s1_semester':          'BK23',  # Semester label
            'g11_s1_school_year':       'BA23',  # placeholder - user will configure
            'g11_s1_section':           'AS25',
            'g11_s1_strand':            'G25',
            'g11_s1_school_name':       'E23',
            'g11_s1_school_id':         'AF23',
            'g11_s1_adviser':           'A49',
            'g11_s1_authorized_person': 'Y49',
            
            # Scholastic Records - Grade 11 Semester 2
            'g11_s2_grade_level':       'AS66' , # Grade Level - CONFIGURE THIS
            'g11_s2_semester':          'BK66',  # Semester label
            'g11_s2_school_year':       'BA66',
            'g11_s2_section':           'AS68',
            'g11_s2_strand':            'G68',
            'g11_s2_school_name':       'E66',
            'g11_s2_school_id':         'AF66',
            'g11_s2_adviser':           'A92',
            'g11_s2_authorized_person': 'Y92',
            
            # # Scholastic Records - Grade 12 Semester 1
            'g12_s1_grade_level':       'AS4',  # Grade Level - CONFIGURE THIS
            'g12_s1_semester':          'BK4',  # Semester label
            'g12_s1_school_year':       'BA4',
            'g12_s1_section':           'AS5',
            'g12_s1_strand':            'G5',
            'g12_s1_school_name':       'E4',
            'g12_s1_school_id':         'AF4',
            'g12_s1_adviser':           'A29',
            'g12_s1_authorized_person': 'Y29',
            
            # # Scholastic Records - Grade 12 Semester 2
            'g12_s2_grade_level':       'AS46',  # Grade Level - CONFIGURE THIS
            'g12_s2_semester':          'BK46',  # Semester label
            'g12_s2_school_year':       'BA46',
            'g12_s2_section':           'AS48',
            'g12_s2_strand':            'G48',
            'g12_s2_school_name':       'E46',
            'g12_s2_school_id':         'AF46',
            'g12_s2_adviser':           'A72',
            'g12_s2_authorized_person': 'Y72'
        }
        
        # Subject grades cell mapping - user will configure these
        # Format: {(grade_level, semester, subject_code): {'type': cell, 'name': cell, 'q1': cell, 'q2': cell, 'q3': cell, 'q4': cell, 'final': cell, 'action': cell}}
        # Example: (11, 1, 'ENG'): {'type': 'A10', 'name': 'B10', 'q1': 'C10', 'q2': 'D10', 'q3': 'E10', 'q4': 'F10', 'final': 'G10', 'action': 'H10'}
        self.subject_cells = {}  # Format: {(grade_level, semester, subject_name): {'q1/q3': cell, 'q2/q4': cell, 'final': cell, 'action': cell}}
        
        # AUTOENCODING CONFIG: Define starting cells for each semester
        self.semester_subject_config = {
            (11, 1): {
                'type_col': 'A',
                'name_col': 'I',
                'q1_col': 'AT',
                'q2_col': 'AY',
                'start_row': 31
            },
            (11, 2): {
                'type_col': 'A',
                'name_col': 'I',
                'q3_col': 'AT',
                'q4_col': 'AY',
                'start_row': 74
            },
            #Grade 12 - configure these when you have the coordinates
            (12, 1): {
                'type_col': 'A',
                'name_col': 'I',
                'q1_col': 'AT',
                'q2_col': 'AY',
                'start_row': 11  # Change to actual starting row
            },
            (12, 2): {
                'type_col': 'A',
                'name_col': 'I',
                'q3_col': 'AT',
                'q4_col': 'AY',
                'start_row': 54  # Change to actual starting row
            },
        }
        
        # REMEDIAL CLASSES AUTO-ENCODING CONFIG
        self.semester_remedial_config = {
            (11, 1): {
                'type_col': 'A',
                'name_col': 'I',
                'sem_final_col': 'AT',
                'remedial_mark_col': 'AY',
                'start_row': 58
            },
            (11, 2): {
                'type_col': 'A',
                'name_col': 'I',
                'sem_final_col': 'AT',
                'remedial_mark_col': 'AY',
                'start_row': 101
            },
            (12, 1): {
                'type_col': 'A',
                'name_col': 'I',
                'sem_final_col': 'AT',
                'remedial_mark_col': 'AY',
                'start_row': 38
            },
            (12, 2): {
                'type_col': 'A',
                'name_col': 'I',
                'sem_final_col': 'AT',
                'remedial_mark_col': 'AY',
                'start_row': 81
            },
        }

    def _convert_value(self, field_name, value):
        """Convert database values to appropriate format for Excel.
        Handles boolean fields that should be Yes/No."""
        if value is None or value == '':
            return ''
        
        # Fields that should be Yes/No
        yes_no_fields = ['hs_completer', 'jhs_completer', 'pept_passer', 'als_passer']
        
        if field_name in yes_no_fields:
            # Convert boolean/0/1 to Yes/No
            if isinstance(value, bool):
                return "Yes" if value else "No"
            if isinstance(value, int):
                return "Yes" if value == 1 else "No"
            # Handle string values like "True", "False", "1", "0"
            str_val = str(value).strip().lower()
            if str_val in ['true', '1', 'yes']:
                return "Yes"
            elif str_val in ['false', '0', 'no']:
                return "No"
            return value
        
        # Handle date fields - ensure they're formatted properly
        date_fields = ['birth_date', 'shs_admission_date', 'grad_completion_date', 'exam_assessment_date', 'shs_graduation_date']
        if field_name in date_fields:
            # If it's a date object, convert to string
            if hasattr(value, 'strftime'):
                return str(value)
            return str(value).strip()
        
        return str(value).strip()

    def get_scholastic_records(self, lrn):
        """Fetch scholastic records for a student from database."""
        if not self.db_manager:
            return {}

        try:
            records = self.db_manager.execute_query(
                """SELECT 
    sr.id,
    sr.grade_level,
    sr.semester,
    sr.school_year,
    sr.section,
    sr.school_name,
    sr.school_id,
    sr.adviser,
    sr.authorized_person,
    st.strand_name,
    sm.subject_name,
    sm.subject_code,
    sm.subject_type,
    s.q1_grade,
    s.q2_grade,
    s.q3_grade,
    s.q4_grade,
    s.final_grade,
    s.action_taken,
    s.sequence

FROM scholastic_records sr
LEFT JOIN subjects s 
    ON sr.id = s.record_id
LEFT JOIN subject_masters sm 
    ON s.subject_id = sm.subject_id
LEFT JOIN strands st            
    ON sr.strand_id = st.strand_id
WHERE sr.student_lrn = %s
ORDER BY 
    sr.grade_level,
    sr.semester,
    s.sequence,
    sm.subject_name;""",
                (lrn,)
            )
            return records if records else []
        except Exception as e:
            print(f"Error fetching scholastic records: {e}")
            return []

    def get_remedial_records(self, lrn, grade_level, semester):
        """Fetch remedial records for a student by grade and semester."""
        if not self.db_manager or not lrn:
            return []

        try:
            records = self.db_manager.execute_query(
                """SELECT 
    rc.id,
    rc.conducted_from,
    rc.conducted_to,
    rc.sem_final_grade,
    rc.remedial_class_mark,
    rc.recomputed_final_grade,
    rc.action_taken,
    sm.subject_name,
    sm.subject_type
FROM remedial_classes rc
LEFT JOIN scholastic_records sr ON rc.record_id = sr.id
LEFT JOIN subject_masters sm ON rc.subject_id = sm.subject_id
WHERE sr.student_lrn = %s AND sr.grade_level = %s AND sr.semester = %s
ORDER BY 
    CASE 
        WHEN sm.subject_type = 'Core' THEN 1
        WHEN sm.subject_type = 'Applied' THEN 2
        WHEN sm.subject_type = 'Specialized' THEN 3
        ELSE 4
    END,
    sm.subject_name;""",
                (lrn, grade_level, semester)
            )
            return records if records else []
        except Exception as e:
            print(f"Error fetching remedial records: {e}")
            return []

    def export_student_sf10(self, student_data, output_path, lrn=None):
        """
        Exports student data and scholastic records to SF-10 Excel template.
        Only writes to top-left cell of each merged region.
        Grade 11 records go to FRONT sheet, Grade 12 records go to BACK sheet.
        
        Args:
            student_data: dict with student personal/eligibility info
            output_path: path to save the Excel file
            lrn: student LRN to fetch scholastic records (optional)
        """
        try:
            print(f"\n=== EXPORT START for LRN: {lrn} ===")
            print(f"Student data keys: {student_data.keys()}")
            print(f"Initial grad_completion_date: {student_data.get('grad_completion_date')}")
            
            # Load workbook (preserve formulas/styles)
            wb = openpyxl.load_workbook(self.template_path, data_only=False)
            sheet_front = wb['FRONT']
            sheet_back = wb['BACK']  # Load BACK sheet for Grade 12 records

            # Fill student basic info on FRONT sheet – safely using top-left cells only
            # If LRN provided, fetch latest student fields (awards, shs_gen_ave) from DB to ensure we have current values
            if lrn and self.db_manager:
                try:
                    stu_rows = self.db_manager.execute_query(
                        "SELECT awards_honors, shs_gen_ave, grad_completion_date FROM students WHERE lrn = %s",
                        (lrn,)
                    )
                    print(f"DB Query result: {stu_rows}")
                    if stu_rows and len(stu_rows) > 0:
                        db_student = stu_rows[0]
                        print(f"DB grad_completion_date: {db_student.get('grad_completion_date')}")
                        # Only set if not present in passed student_data
                        if 'awards_honors' not in student_data or not student_data.get('awards_honors'):
                            student_data['awards_honors'] = db_student.get('awards_honors')
                        if 'shs_gen_ave' not in student_data or not student_data.get('shs_gen_ave'):
                            student_data['shs_gen_ave'] = db_student.get('shs_gen_ave')
                        if 'grad_completion_date' not in student_data or not student_data.get('grad_completion_date'):
                            student_data['grad_completion_date'] = db_student.get('grad_completion_date')
                            print(f"Updated grad_completion_date from DB: {student_data['grad_completion_date']}")
                except Exception as e:
                    print(f"Failed to fetch student awards/dates from DB: {e}")

            for field, cell_ref in self.field_cells.items():
                # Skip scholastic record fields (g11_s1_*, g12_s2_*, etc.) - they're handled separately
                if field.startswith('g') and len(field) > 1 and field[1].isdigit():
                    continue
                
                # Debug for grad_completion_date
                if field == 'grad_completion_date':
                    print(f"\n### GRAD_COMPLETION_DATE DEBUG ###")
                    print(f"  Field: {field}, Cell: {cell_ref}")
                    print(f"  Field in data: {field in student_data}")
                    print(f"  Value: {student_data.get(field)}")
                    print(f"  Is None: {student_data.get(field) is None}")
                
                if field in student_data and student_data[field] is not None:
                    value = self._convert_value(field, student_data[field])

                    if field == 'grad_completion_date':
                        print(f"  Converted: '{value}'")
                        print(f"  Writing to cell: {cell_ref}")
                    
                    # awards_honors should be written to the BACK sheet (per template location)
                    if field == 'awards_honors':
                        try:
                            sheet_back[cell_ref] = value
                        except Exception as e:
                            print(f"Failed writing awards_honors to BACK sheet cell {cell_ref}: {e}")
                    else:
                        try:
                            sheet_front[cell_ref] = value
                            if field == 'grad_completion_date':
                                print(f"  SUCCESS! Cell {cell_ref} = {sheet_front[cell_ref].value}")
                        except Exception as e:
                            print(f"Failed writing {field} to FRONT sheet cell {cell_ref}: {e}")
                elif field == 'grad_completion_date':
                    print(f"  NOT writing - condition failed (in_data={field in student_data}, is_not_none={student_data.get(field) is not None})")


            # Fetch and add scholastic records if lrn is provided
            if lrn:
                scholastic_records = self.get_scholastic_records(lrn)
                self._write_scholastic_records(sheet_front, sheet_back, scholastic_records)

            wb.save(output_path)
            print(f"Successfully exported to: {output_path}")
            print(f"=== EXPORT END ===\n")
            return output_path

        except Exception as e:
            print(f"Export failed: {str(e)}")
            raise  # Let the error show in console for debugging

    def _write_scholastic_records(self, sheet_front, sheet_back, records):
        """Write scholastic records to the appropriate worksheet.
        Grade 11 records go to FRONT sheet.
        Grade 12 records go to BACK sheet.
        Uses auto-encoding to assign cells based on configuration."""
        if not records:
            return
        
        # Group records by grade_level and semester
        grouped = {}
        for record in records:
            grade = int(record.get('grade_level'))  # Convert to int
            sem = int(record.get('semester'))       # Convert to int
            key = (grade, sem)
            if key not in grouped:
                grouped[key] = {
                    'metadata': record,
                    'subjects': []
                }
            if record.get('subject_name'):
                grouped[key]['subjects'].append(record)
        
        # Write metadata and subjects for each semester
        for (grade, sem), data in grouped.items():
            meta = data['metadata']
            
            # Determine which sheet to write to
            sheet = sheet_front if grade == 11 else sheet_back
            
            # Write semester metadata
            meta_key_grade_level = f"g{grade}_s{sem}_grade_level"
            meta_key_semester = f"g{grade}_s{sem}_semester"
            meta_key = f"g{grade}_s{sem}_school_year"
            meta_key_section = f"g{grade}_s{sem}_section"
            meta_key_strand = f"g{grade}_s{sem}_strand"
            meta_key_school = f"g{grade}_s{sem}_school_name"
            meta_key_school_id = f"g{grade}_s{sem}_school_id"
            meta_key_adviser = f"g{grade}_s{sem}_adviser"
            meta_key_authorized = f"g{grade}_s{sem}_authorized_person"
            
            # Write grade level
            if meta_key_grade_level in self.field_cells:
                cell_ref = self.field_cells[meta_key_grade_level]
                sheet[cell_ref] = grade
            
            # Write semester number as short label (1ST / 2ND)
            if meta_key_semester in self.field_cells:
                cell_ref = self.field_cells[meta_key_semester]
                if sem == 1:
                    sem_label = "1ST"
                elif sem == 2:
                    sem_label = "2ND"
                else:
                    sem_label = str(sem)
                sheet[cell_ref] = sem_label
            
            if meta_key in self.field_cells:
                cell_ref = self.field_cells[meta_key]
                sheet[cell_ref] = meta.get('school_year', '')
            
            if meta_key_section in self.field_cells:
                cell_ref = self.field_cells[meta_key_section]
                sheet[cell_ref] = meta.get('section', '')
            
            if meta_key_strand in self.field_cells:
                cell_ref = self.field_cells[meta_key_strand]
                sheet[cell_ref] = meta.get('strand_name', '')
            
            if meta_key_school in self.field_cells:
                cell_ref = self.field_cells[meta_key_school]
                sheet[cell_ref] = meta.get('school_name', '')
            
            if meta_key_school_id in self.field_cells:
                cell_ref = self.field_cells[meta_key_school_id]
                sheet[cell_ref] = meta.get('school_id', '')
            
            if meta_key_adviser in self.field_cells:
                cell_ref = self.field_cells[meta_key_adviser]
                sheet[cell_ref] = meta.get('adviser', '')
            
            if meta_key_authorized in self.field_cells:
                cell_ref = self.field_cells[meta_key_authorized]
                sheet[cell_ref] = meta.get('authorized_person', '')
            
            # Write subjects using auto-encoding if configuration exists
            semester_key = (grade, sem)
            print(semester_key) 
            print(self.semester_subject_config)
            print(semester_key in self.semester_subject_config)
            if semester_key in self.semester_subject_config:
                self._write_subjects_auto(sheet, data['subjects'], grade, sem)
            else:
                # Fallback to manual configuration if no auto-config
                self._write_subjects_manual(sheet, data['subjects'], grade, sem)
            
            # Write remedial classes if any exist for this semester
            remedial_records = self.get_remedial_records(data['metadata'].get('student_lrn'), grade, sem)
            if remedial_records and semester_key in self.semester_remedial_config:
                self._write_remedial_auto(sheet, remedial_records, grade, sem)
    
    def _write_subjects_auto(self, sheet, subjects, grade, semester):
        """Auto-encode subjects to cells based on configuration."""
        config = self.semester_subject_config[(grade, semester)]
        start_row = config['start_row']
        
        # Write each subject sequentially starting from start_row
        for idx, subject in enumerate(subjects):
            current_row = start_row + idx
            subject_type = subject.get('subject_type', '')
            subject_name = subject.get('subject_name', '')
            
            # Type cell (e.g., A31, A32, A33, ...)
            type_cell = f"{config['type_col']}{current_row}"
            sheet[type_cell] = subject_type
            print(f"Writing subject type '{subject_type}' to cell {type_cell}")
            
            # Name cell (e.g., I31, I32, I33, ...)
            name_cell = f"{config['name_col']}{current_row}"
            sheet[name_cell] = subject_name
            print(f"Writing subject name '{subject_name}' to cell {name_cell}")
            
            # Quarter 1 or 3 cell (e.g., AT31, AT32, AT33, ...)
            if semester == 1:
                q1_col = config.get('q1_col')
                q1_value = subject.get('q1_grade')
                if q1_col and q1_value is not None:
                    q1_cell = f"{q1_col}{current_row}"
                    sheet[q1_cell] = q1_value
                    print(f"Writing Q1 grade {q1_value} to cell {q1_cell}")
                    
                q2_col = config.get('q2_col')
                q2_value = subject.get('q2_grade')
                if q2_col and q2_value is not None:
                    q2_cell = f"{q2_col}{current_row}"
                    sheet[q2_cell] = q2_value
                    print(f"Writing Q2 grade {q2_value} to cell {q2_cell}")
            else:
                # Semester 2: Q3 and Q4
                q3_col = config.get('q3_col')
                q3_value = subject.get('q3_grade')
                if q3_col and q3_value is not None:
                    q3_cell = f"{q3_col}{current_row}"
                    sheet[q3_cell] = q3_value
                    print(f"Writing Q3 grade {q3_value} to cell {q3_cell}")
                    
                q4_col = config.get('q4_col')
                q4_value = subject.get('q4_grade')
                if q4_col and q4_value is not None:
                    q4_cell = f"{q4_col}{current_row}"
                    sheet[q4_cell] = q4_value
                    print(f"Writing Q4 grade {q4_value} to cell {q4_cell}")
    
    def _write_subjects_manual(self, sheet, subjects, grade, semester):
        """Fallback: Write subjects using manual cell configuration (if provided)."""
        for subject in subjects:
            subject_name = subject.get('subject_name', '')
            subject_code = subject.get('subject_code', '')
            subject_type = subject.get('subject_type', '')
            
            # Create key for looking up subject cells: (grade_level, semester, subject_code)
            subject_key = (grade, semester, subject_code)
            
            # Check if this subject's cells are configured by user
            if subject_key in self.subject_cells:
                cell_config = self.subject_cells[subject_key]
                
                # Write subject type (Core/Applied/Specialized) to Excel
                if 'type' in cell_config and subject_type:
                    sheet[cell_config['type']] = subject_type
                    print(f"Writing subject type '{subject_type}' to cell {cell_config['type']}")
                
                # Write subject name to Excel
                if 'name' in cell_config and subject_name:
                    sheet[cell_config['name']] = subject_name
                    print(f"Writing subject name '{subject_name}' to cell {cell_config['name']}")
                
                # Determine quarter labels based on semester
                if semester == 1:
                    q1_key, q2_key = 'q1', 'q2'
                else:
                    q1_key, q2_key = 'q3', 'q4'
                
                # Write Quarter 1 (or Q3) grade
                if q1_key in cell_config:
                    q1_value = subject.get(f'{q1_key}_grade')
                    if q1_value is not None:
                        sheet[cell_config[q1_key]] = q1_value
                        print(f"Writing {q1_key.upper()} grade {q1_value} to cell {cell_config[q1_key]}")
                
                # Write Quarter 2 (or Q4) grade
                if q2_key in cell_config:
                    q2_value = subject.get(f'{q2_key}_grade')
                    if q2_value is not None:
                        sheet[cell_config[q2_key]] = q2_value
                        print(f"Writing {q2_key.upper()} grade {q2_value} to cell {cell_config[q2_key]}")
                
                # Write Final grade if configured
                if 'final' in cell_config:
                    final_value = subject.get('final_grade')
                    if final_value is not None:
                        sheet[cell_config['final']] = final_value
                        print(f"Writing final grade {final_value} to cell {cell_config['final']}")
                
                # Write Action taken if configured
                if 'action' in cell_config:
                    action_value = subject.get('action_taken')
                    if action_value is not None:
                        sheet[cell_config['action']] = action_value
                        print(f"Writing action '{action_value}' to cell {cell_config['action']}")

    def _write_remedial_auto(self, sheet, remedial_records, grade, semester):
        """Auto-encode remedial records to cells based on configuration."""
        if not remedial_records:
            return
        
        config = self.semester_remedial_config.get((grade, semester))
        if not config:
            return
        
        start_row = config['start_row']
        
        # Write each remedial record sequentially starting from start_row
        for idx, record in enumerate(remedial_records):
            current_row = start_row + idx
            subject_type = record.get('subject_type', '')
            subject_name = record.get('subject_name', '')
            sem_final = record.get('sem_final_grade')
            remedial_mark = record.get('remedial_class_mark')
            
            # Type cell (e.g., A58, A59, A60...)
            type_cell = f"{config['type_col']}{current_row}"
            sheet[type_cell] = subject_type
            print(f"Writing remedial type '{subject_type}' to cell {type_cell}")
            
            # Name cell (e.g., I58, I59, I60...)
            name_cell = f"{config['name_col']}{current_row}"
            sheet[name_cell] = subject_name
            print(f"Writing remedial subject '{subject_name}' to cell {name_cell}")
            
            # Sem Final cell (e.g., AT58, AT59, AT60...)
            sem_final_cell = f"{config['sem_final_col']}{current_row}"
            if sem_final is not None:
                sheet[sem_final_cell] = sem_final
                print(f"Writing remedial sem final {sem_final} to cell {sem_final_cell}")
            
            # Remedial Mark cell (e.g., AY58, AY59, AY60...)
            remedial_mark_cell = f"{config['remedial_mark_col']}{current_row}"
            if remedial_mark is not None:
                sheet[remedial_mark_cell] = remedial_mark
                print(f"Writing remedial mark {remedial_mark} to cell {remedial_mark_cell}")


