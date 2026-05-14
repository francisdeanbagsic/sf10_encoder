class StudentModel:
    def __init__(self, db_manager):
        self.db = db_manager

    def add_student(self, data):
        query = """
        INSERT INTO students (
            lrn, last_name, first_name, middle_name, birth_date, sex, shs_admission_date,
            hs_completer, hs_gen_ave, jhs_completer, jhs_gen_ave, grad_completion_date,
            prev_school_name, prev_school_address, pept_passer, pept_rating, als_passer,
            als_rating, others_specify, exam_assessment_date, clc_name_address,
            strand_id, shs_gen_ave, awards_honors, shs_graduation_date
        ) VALUES (
            %(lrn)s, %(last_name)s, %(first_name)s, %(middle_name)s, %(birth_date)s, %(sex)s, %(shs_admission_date)s,
            %(hs_completer)s, %(hs_gen_ave)s, %(jhs_completer)s, %(jhs_gen_ave)s, %(grad_completion_date)s,
            %(prev_school_name)s, %(prev_school_address)s, %(pept_passer)s, %(pept_rating)s, %(als_passer)s,
            %(als_rating)s, %(others_specify)s, %(exam_assessment_date)s, %(clc_name_address)s,
            %(strand_id)s, %(shs_gen_ave)s, %(awards_honors)s, %(shs_graduation_date)s
        )
        """
        return self.db.execute_query(query, data)

    def get_student(self, lrn):
        query = "SELECT * FROM students WHERE lrn = %s"
        results = self.db.execute_query(query, (lrn,))
        return results[0] if results else None

    def search_students(self, search_term):
        query = """
        SELECT * FROM students 
        WHERE lrn LIKE %s OR last_name LIKE %s OR first_name LIKE %s
        """
        term = f"%{search_term}%"
        return self.db.execute_query(query, (term, term, term))

    def update_student(self, lrn, data):
        query = """
        UPDATE students SET
            last_name = %(last_name)s,
            first_name = %(first_name)s,
            middle_name = %(middle_name)s,
            birth_date = %(birth_date)s,
            sex = %(sex)s,
            shs_admission_date = %(shs_admission_date)s,
            hs_completer = %(hs_completer)s,
            hs_gen_ave = %(hs_gen_ave)s,
            jhs_completer = %(jhs_completer)s,
            jhs_gen_ave = %(jhs_gen_ave)s,
            grad_completion_date = %(grad_completion_date)s,
            prev_school_name = %(prev_school_name)s,
            prev_school_address = %(prev_school_address)s,
            pept_passer = %(pept_passer)s,
            pept_rating = %(pept_rating)s,
            als_passer = %(als_passer)s,
            als_rating = %(als_rating)s,
            others_specify = %(others_specify)s,
            exam_assessment_date = %(exam_assessment_date)s,
            clc_name_address = %(clc_name_address)s,
            strand_id = %(strand_id)s,
            shs_gen_ave = %(shs_gen_ave)s,
            awards_honors = %(awards_honors)s,
            shs_graduation_date = %(shs_graduation_date)s
        WHERE lrn = %(lrn_where)s
        """
        # Add lrn to params for WHERE clause with different key
        params = data.copy()
        params['lrn_where'] = lrn
        return self.db.execute_query(query, params)

    # Dashboard Statistics Methods
    def get_total_students(self):
        """Get total number of registered students"""
        query = "SELECT COUNT(*) as total FROM students"
        results = self.db.execute_query(query)
        return results[0]['total'] if results else 0

    def get_gender_stats(self):
        """Get count of male and female students"""
        query = """
        SELECT 
            sex,
            COUNT(*) as count
        FROM students
        GROUP BY sex
        """
        results = self.db.execute_query(query)
        stats = {'MALE': 0, 'FEMALE': 0}
        if results:
            for row in results:
                stats[row['sex']] = row['count']
        return stats

    def get_strand_stats(self):
        """Get count of students grouped by strand from scholastic_records (more accurate)"""
        # First, get strand counts
        strand_query = """
        SELECT
            s.strand_name,
            s.strand_code,
            COUNT(DISTINCT sr.student_lrn) as count
        FROM strands s
        LEFT JOIN scholastic_records sr ON s.strand_id = sr.strand_id
        GROUP BY s.strand_id, s.strand_name, s.strand_code
        ORDER BY COUNT(DISTINCT sr.student_lrn) DESC, s.strand_name
        """
        strand_results = self.db.execute_query(strand_query) or []

        # Get count of students with scholastic records but no strand assigned
        unassigned_query = """
        SELECT COUNT(DISTINCT sr.student_lrn) as count
        FROM scholastic_records sr
        WHERE sr.strand_id IS NULL
        """
        unassigned_result = self.db.execute_query(unassigned_query)
        unassigned_count = unassigned_result[0]['count'] if unassigned_result else 0

        # Add unassigned if there are any
        if unassigned_count > 0:
            strand_results.append({
                'strand_name': 'Unassigned',
                'strand_code': 'N/A',
                'count': unassigned_count
            })

        return strand_results
        """Get number of Form 137 exports today"""
        query = """
        SELECT COUNT(*) as count
        FROM form_137_exports
        WHERE DATE(export_date) = CURDATE()
        """
        results = self.db.execute_query(query)
        return results[0]['count'] if results else 0

    def get_students_per_school_year(self):
        """Get count of students grouped by school year from scholastic records"""
        query = """
        SELECT 
            sr.school_year,
            COUNT(DISTINCT sr.student_lrn) as count
        FROM scholastic_records sr
        WHERE sr.school_year IS NOT NULL
        GROUP BY sr.school_year
        ORDER BY sr.school_year DESC
        """
        results = self.db.execute_query(query)
        return results if results else []

    def get_form137_exports_by_date(self, days=7):
        """Get Form 137 exports grouped by date for the last N days"""
        query = f"""
        SELECT 
            DATE(export_date) as export_date,
            COUNT(*) as count
        FROM form_137_exports
        WHERE export_date >= DATE_SUB(CURDATE(), INTERVAL {days} DAY)
        GROUP BY DATE(export_date)
        ORDER BY export_date DESC
        """
        results = self.db.execute_query(query)
        return results if results else []

    def record_form137_export(self, student_lrn, export_type='PDF', exported_by='System'):
        """Record a Form 137 export"""
        query = """
        INSERT INTO form_137_exports (student_lrn, export_type, exported_by)
        VALUES (%s, %s, %s)
        """
        return self.db.execute_query(query, (student_lrn, export_type, exported_by))