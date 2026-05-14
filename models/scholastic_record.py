from datetime import datetime


class ScholasticRecordModel:
    def __init__(self, db_manager):
        self.db = db_manager

    def add_subject_grade(self, lrn, grade_level, semester, subject_entry, curriculum_year_id=None, metadata=None):
        """
        Add a subject grade to a scholastic record.
        
        Args:
            lrn: Student LRN
            grade_level: 11 or 12
            semester: 1 or 2
            subject_entry: dict with subject_id, q1_grade, q2_grade, final_grade, action_taken
                          (Q1/Q2 for semester 1, Q3/Q4 for semester 2 - stored as q1_grade/q2_grade in entry)
            curriculum_year_id: curriculum year id
            metadata: dict with strand_id, school_name, school_id, grade_level, school_year, section
        """
        if metadata is None:
            metadata = {}
        
        try:
            # Use school_year from metadata if provided, otherwise use current year
            school_year = metadata.get('school_year') or datetime.now().strftime("%Y")
            
            # Check if scholastic record exists
            existing = self.db.execute_query(
                """SELECT id FROM scholastic_records 
                   WHERE student_lrn = %s AND grade_level = %s AND semester = %s AND school_year = %s""",
                (lrn, grade_level, semester, school_year)
            )
            
            if existing:
                record_id = existing[0]['id']
            else:
                # Create new scholastic record with metadata
                query = """
                INSERT INTO scholastic_records 
                (student_lrn, grade_level, semester, school_year, strand_id, school_name, school_id, section, adviser, authorized_person)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                strand_id = metadata.get('strand_id')
                school_name = metadata.get('school_name', '')
                school_id = metadata.get('school_id', '')
                section = metadata.get('section', '')
                adviser = metadata.get('adviser', '')
                authorized_person = metadata.get('authorized_person', '')
                
                self.db.execute_query(query, (lrn, grade_level, semester, school_year, strand_id, school_name, school_id, section, adviser, authorized_person))
                
                # Get the newly created record ID
                new_record = self.db.execute_query(
                    """SELECT id FROM scholastic_records 
                       WHERE student_lrn = %s AND grade_level = %s AND semester = %s AND school_year = %s""",
                    (lrn, grade_level, semester, school_year)
                )
                if not new_record:
                    raise Exception(f"Failed to create scholastic record for student {lrn}. Student may not exist in the database.")
                record_id = new_record[0]['id']
            
            # Get the next sequence number for this record
            seq_result = self.db.execute_query(
                """SELECT COUNT(*) as count FROM subjects WHERE record_id = %s""",
                (record_id,)
            )
            sequence = seq_result[0]['count'] if seq_result else 0
            
            # Insert the subject grade
            # For semester 1: use q1_grade, q2_grade (Q1, Q2)
            # For semester 2: use q3_grade, q4_grade (Q3, Q4) - stored in subject_entry as q1_grade, q2_grade
            if semester == 1:
                query = """
                INSERT INTO subjects (record_id, subject_id, sequence, q1_grade, q2_grade, final_grade, action_taken)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
            else:  # semester == 2
                query = """
                INSERT INTO subjects (record_id, subject_id, sequence, q3_grade, q4_grade, final_grade, action_taken)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
            
            self.db.execute_query(query, (
                record_id,
                subject_entry.get('subject_id'),
                sequence,
                subject_entry.get('q1_grade'),
                subject_entry.get('q2_grade'),
                subject_entry.get('final_grade'),
                subject_entry.get('action_taken')
            ))
            
        except Exception as e:
            print(f"Error adding subject grade: {e}")
            raise

    def add_remedial_record(self, lrn, remedial_entry, grade_level=None, semester=None, school_year=None):
        """
        Add a remedial class record.
        
        Args:
            lrn: Student LRN
            remedial_entry: dict with subject_id, sem_final_grade, remedial_class_mark, recomputed_final_grade, action_taken
            grade_level: Optional grade level (11 or 12) to link to correct semester record
            semester: Optional semester (1 or 2) to link to correct semester record
            school_year: Optional school year (defaults to current year)
        """
        try:
            if school_year is None:
                school_year = datetime.now().strftime("%Y")
            
            # If grade_level and semester provided, find the specific record
            if grade_level is not None and semester is not None:
                records = self.db.execute_query(
                    """SELECT id FROM scholastic_records 
                       WHERE student_lrn = %s AND grade_level = %s AND semester = %s AND school_year = %s""",
                    (lrn, grade_level, semester, school_year)
                )
            else:
                # Fallback: Get the most recent scholastic record for this student
                records = self.db.execute_query(
                    """SELECT id FROM scholastic_records 
                       WHERE student_lrn = %s AND school_year = %s 
                       ORDER BY grade_level DESC, semester DESC LIMIT 1""",
                    (lrn, school_year)
                )
            
            if not records:
                # Create a default scholastic record if none exists
                default_grade = grade_level if grade_level else 12
                default_sem = semester if semester else 2
                self.db.execute_query(
                    """INSERT INTO scholastic_records 
                       (student_lrn, grade_level, semester, school_year, school_name, school_id, section, adviser, authorized_person)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (lrn, default_grade, default_sem, school_year, "", "", "", "", "")
                )
                records = self.db.execute_query(
                    """SELECT id FROM scholastic_records 
                       WHERE student_lrn = %s AND grade_level = %s AND semester = %s AND school_year = %s""",
                    (lrn, default_grade, default_sem, school_year)
                )
                if not records:
                    raise Exception(f"Failed to create scholastic record for student {lrn}. Student may not exist in the database.")
            
            record_id = records[0]['id']
            
            # Insert remedial record with conducted dates
            query = """
            INSERT INTO remedial_classes (record_id, subject_id, conducted_from, conducted_to, sem_final_grade, remedial_class_mark, recomputed_final_grade, action_taken)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.db.execute_query(query, (
                record_id,
                remedial_entry.get('subject_id'),
                remedial_entry.get('conducted_from'),
                remedial_entry.get('conducted_to'),
                remedial_entry.get('sem_final_grade'),
                remedial_entry.get('remedial_class_mark'),
                remedial_entry.get('recomputed_final_grade'),
                remedial_entry.get('action_taken')
            ))
            
        except Exception as e:
            print(f"Error adding remedial record: {e}")
            raise
