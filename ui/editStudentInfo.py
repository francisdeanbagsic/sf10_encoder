import customtkinter as ctk
from tkinter import messagebox
from models.student import StudentModel
from tkcalendar import DateEntry
from datetime import datetime
from .scrollable_combobox import SearchableComboBox
import threading

class EditStudentInfo(ctk.CTkFrame):
    def __init__(self, parent, controller, student_lrn):
        super().__init__(parent)
        self.controller = controller
        self.student_lrn = student_lrn
        self.loaded_lrn = student_lrn
        self.parent_window = parent  # Store the parent Toplevel window
        self.available_subjects = []  # Cache of curriculum subjects
        self.new_subjects_data = {}  # Store new subjects added: {grade_sem: [{subject_name, q1, q2, final}, ...]}
        self.existing_subject_ids = {}  # Track which subjects exist in DB        
        # Cache user edits per semester selection so switching retains changes
        # keyed by semester_choice string, value: {'existing': [...], 'new': [...]}
        self.semester_cache = {}
        self.current_semester = None
        # track whether current semester has unsaved changes
        self.sem_dirty = False
        # Handle window close event
        self.parent_window.protocol("WM_DELETE_WINDOW", self.on_close)        
        print(f"Initializing EditStudentInfo for LRN: {student_lrn}")
        
        # Title
        self.title = ctk.CTkLabel(self, text="Edit Student Information", font=ctk.CTkFont(size=20, weight="bold"))
        self.title.pack(pady=10)
        
        # Loading Progress Frame
        self.progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.progress_frame.pack(fill="x", padx=20, pady=10)
        
        self.progress_label = ctk.CTkLabel(self.progress_frame, text="Loading student information...", font=ctk.CTkFont(size=10))
        self.progress_label.pack(anchor="w", pady=(0, 5))
        
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=400)
        self.progress_bar.pack(fill="x", pady=5)
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(self.progress_frame, text="0%", font=ctk.CTkFont(size=9, slant="italic"))
        self.status_label.pack(anchor="e", pady=(0, 5))
        
        # Create tabview for organized grouping
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Add tabs
        self.tabview.add("Personal Info")
        self.tabview.add("Eligibility")
        self.tabview.add("Scholastic Records")
        
        # === PERSONAL INFO TAB ===
        personal_tab = self.tabview.tab("Personal Info")
        personal_tab.grid_columnconfigure(1, weight=1)
        
        self.lrn_entry = self.create_input(personal_tab, "LRN (Learner Reference Number):", 0)
        self.last_name_entry = self.create_input(personal_tab, "Last Name:", 1)
        self.first_name_entry = self.create_input(personal_tab, "First Name:", 2)
        self.middle_name_entry = self.create_input(personal_tab, "Middle Name:", 3)
        
        # Birth Date
        ctk.CTkLabel(personal_tab, text="Birth Date:").grid(row=4, column=0, sticky="e", padx=10, pady=5)
        # keep default date for unmodified calendars
        self.default_date = datetime.now().date()
        self.dob_entry = DateEntry(personal_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.dob_entry.grid(row=4, column=1, sticky="w", padx=10, pady=5)
        
        # Sex
        ctk.CTkLabel(personal_tab, text="Sex:").grid(row=5, column=0, sticky="e", padx=10, pady=5)
        self.sex_var = ctk.StringVar(value="MALE")
        self.sex_menu = ctk.CTkOptionMenu(personal_tab, values=["MALE", "FEMALE"], variable=self.sex_var)
        self.sex_menu.grid(row=5, column=1, sticky="w", padx=10, pady=5)
        
        # SHS Admission Date
        ctk.CTkLabel(personal_tab, text="SHS Admission Date:").grid(row=6, column=0, sticky="e", padx=10, pady=5)
        self.shs_admission_date_entry = DateEntry(personal_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.shs_admission_date_entry.grid(row=6, column=1, sticky="w", padx=10, pady=5)
        
        # === ELIGIBILITY TAB ===
        eligibility_tab = self.tabview.tab("Eligibility")
        eligibility_tab.grid_columnconfigure(1, weight=1)
        
        # High School
        ctk.CTkLabel(eligibility_tab, text="High School Completer:").grid(row=0, column=0, sticky="e", padx=10, pady=5)
        self.hs_completer_var = ctk.StringVar(value="No")
        self.hs_completer_menu = ctk.CTkOptionMenu(eligibility_tab, values=["Yes", "No"], variable=self.hs_completer_var)
        self.hs_completer_menu.grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        self.hs_gen_ave_entry = self.create_input(eligibility_tab, "HS General Average:", 1)
        
        ctk.CTkLabel(eligibility_tab, text="JHS Completer:").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.jhs_completer_var = ctk.StringVar(value="No")
        self.jhs_completer_menu = ctk.CTkOptionMenu(eligibility_tab, values=["Yes", "No"], variable=self.jhs_completer_var)
        self.jhs_completer_menu.grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        self.jhs_gen_ave_entry = self.create_input(eligibility_tab, "JHS General Average:", 3)
        
        # Graduation Completion Date
        ctk.CTkLabel(eligibility_tab, text="Graduation Completion Date:").grid(row=4, column=0, sticky="e", padx=10, pady=5)
        self.grad_completion_date_entry = DateEntry(eligibility_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.grad_completion_date_entry.grid(row=4, column=1, sticky="w", padx=10, pady=5)
        
        self.prev_school_name_entry = self.create_input(eligibility_tab, "Previous School Name:", 5)
        self.prev_school_address_entry = self.create_input(eligibility_tab, "Previous School Address:", 6)
        
        # PEPT
        ctk.CTkLabel(eligibility_tab, text="PEPT Passer:").grid(row=7, column=0, sticky="e", padx=10, pady=5)
        self.pept_passer_var = ctk.StringVar(value="No")
        self.pept_passer_menu = ctk.CTkOptionMenu(eligibility_tab, values=["Yes", "No"], variable=self.pept_passer_var)
        self.pept_passer_menu.grid(row=7, column=1, sticky="w", padx=10, pady=5)
        
        self.pept_rating_entry = self.create_input(eligibility_tab, "PEPT Rating:", 8)
        
        # ALS
        ctk.CTkLabel(eligibility_tab, text="ALS Passer:").grid(row=9, column=0, sticky="e", padx=10, pady=5)
        self.als_passer_var = ctk.StringVar(value="No")
        self.als_passer_menu = ctk.CTkOptionMenu(eligibility_tab, values=["Yes", "No"], variable=self.als_passer_var)
        self.als_passer_menu.grid(row=9, column=1, sticky="w", padx=10, pady=5)
        
        self.als_rating_entry = self.create_input(eligibility_tab, "ALS Rating:", 10)
        self.others_specify_entry = self.create_input(eligibility_tab, "Others Specify:", 11)
        
        # Exam Assessment Date
        ctk.CTkLabel(eligibility_tab, text="Exam Assessment Date:").grid(row=12, column=0, sticky="e", padx=10, pady=5)
        self.exam_assessment_date_entry = DateEntry(eligibility_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.exam_assessment_date_entry.grid(row=12, column=1, sticky="w", padx=10, pady=5)
        
        self.clc_name_address_entry = self.create_input(eligibility_tab, "CLC Name & Address:", 13)
        
        # === SCHOLASTIC RECORDS TAB ===
        scholastic_tab = self.tabview.tab("Scholastic Records")
        scholastic_tab.grid_columnconfigure(1, weight=1)
        
        # Semester selector
        ctk.CTkLabel(scholastic_tab, text="Select Semester:").grid(row=0, column=0, sticky="e", padx=10, pady=5)
        self.sem_var = ctk.StringVar(value="Grade 11 - Sem 1")
        self.sem_menu = ctk.CTkOptionMenu(
            scholastic_tab, 
            values=["Grade 11 - Sem 1", "Grade 11 - Sem 2", "Grade 12 - Sem 1", "Grade 12 - Sem 2"],
            variable=self.sem_var,
            command=self._on_sem_change
        )
        self.sem_menu.grid(row=0, column=1, sticky="w", padx=10, pady=5)
        # button to save/update current semester grades
        self.save_scholastic_btn = ctk.CTkButton(scholastic_tab, text="Save Grades", fg_color="blue", text_color="white",
                                                 command=self._save_scholastic)
        self.save_scholastic_btn.grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.sem_menu.grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        # Scholastic metadata fields
        self.scol_school_year_entry = self.create_input(scholastic_tab, "School Year:", 1)
        self.scol_section_entry = self.create_input(scholastic_tab, "Section:", 2)
        self.scol_strand_entry = self.create_input(scholastic_tab, "Strand:", 3)
        self.scol_school_name_entry = self.create_input(scholastic_tab, "School Name:", 4)
        self.scol_school_id_entry = self.create_input(scholastic_tab, "School ID:", 5)
        # Adviser and Authorized Person (editable fields)
        self.scol_adviser_entry = self.create_input(scholastic_tab, "Adviser:", 6)
        self.scol_authorized_entry = self.create_input(scholastic_tab, "Authorized Person:", 7)
        
        # Scrollable frame for subjects
        ctk.CTkLabel(scholastic_tab, text="Subjects and Grades:").grid(row=8, column=0, columnspan=2, sticky="w", padx=10, pady=(10, 5))
        self.subjects_frame = ctk.CTkScrollableFrame(scholastic_tab, label_text="Subjects")
        self.subjects_frame.grid(row=9, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        scholastic_tab.grid_rowconfigure(9, weight=1)
        self.scholastic_row_refs = {}  # Store subject row widgets for update
        # ensure current_semester initialized so first load doesn't cache nothing
        self.current_semester = self.sem_var.get()

        
        # Button Frame
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=20)
        
        self.back_btn = ctk.CTkButton(button_frame, text="Back", command=self.go_back, width=100)
        self.back_btn.pack(side="left", padx=10)
        
        # Update Button
        self.update_btn = ctk.CTkButton(button_frame, text="Update Student", command=self.update_student, width=130)
        self.update_btn.pack(side="left", padx=10)
        
        self.msg = ctk.CTkLabel(self, text="", text_color="green")
        self.msg.pack()
        
        # Load student data in background thread
        self.load_student_data_async()
    
    def update_progress(self, value, label_text):
        """Update progress bar from background thread"""
        self.progress_bar.set(value)
        self.progress_label.configure(text=label_text)
        self.status_label.configure(text=f"{int(value*100)}%")
        self.update()
    
    def hide_progress(self):
        """Hide progress bar when loading complete"""
        self.progress_frame.pack_forget()
    
    def on_close(self):
        """Handle window close event"""
        self.controller.deiconify()  # Restore the main dashboard
        self.parent_window.destroy()
    
    def load_student_data_async(self):
        """Load student data asynchronously with progress updates"""
        # Show progress frame
        self.progress_frame.pack(fill="x", padx=20, pady=10, before=self.tabview)
        
        def load_data():
            try:
                model = StudentModel(self.controller.db_manager)
                
                # Step 1: Fetch student data (20%)
                self.after(0, self.update_progress, 0.1, "Fetching student information...")
                student = model.get_student(self.student_lrn)
                
                if not student:
                    self.after(0, lambda: messagebox.showerror("Load Student", f"No student found with LRN: {self.student_lrn}"))
                    self.after(0, self.hide_progress)
                    return
                
                # Step 2: Load personal info (40%)
                self.after(0, self.update_progress, 0.2, "Loading personal information...")
                self.after(0, self._populate_personal_info, student)
                
                # Step 3: Load eligibility info (60%)
                self.after(0, self.update_progress, 0.4, "Loading eligibility information...")
                self.after(0, self._populate_eligibility_info, student)
                
                # Step 4: Fetch available subjects (80%)
                self.after(0, self.update_progress, 0.6, "Loading available subjects...")
                self.available_subjects = self.controller.db_manager.execute_query(
                    "SELECT subject_id, subject_name, subject_code FROM subject_masters ORDER BY subject_name"
                ) or []
                
                # Step 5: Load scholastic records (100%)
                self.after(0, self.update_progress, 0.8, "Loading scholastic records...")
                self.after(0, self.load_scholastic_records, self.sem_var.get())
                
                # Complete
                self.after(0, self.update_progress, 1.0, "Complete!")
                self.after(500, self.hide_progress)  # Hide after 0.5 sec
                
            except Exception as e:
                print(f"Error loading student data: {e}")
                import traceback
                traceback.print_exc()
                self.after(0, lambda: messagebox.showerror("Error", f"Error loading student: {e}"))
                self.after(0, self.hide_progress)
        
        # Run in background thread
        thread = threading.Thread(target=load_data, daemon=True)
        thread.start()
    
    def _populate_personal_info(self, student):
        """Populate personal info fields"""
        try:
            # Personal info
            self.lrn_entry.delete(0, "end")
            self.lrn_entry.insert(0, student.get('lrn', ''))
            self.last_name_entry.delete(0, "end")
            self.last_name_entry.insert(0, student.get('last_name', ''))
            self.first_name_entry.delete(0, "end")
            self.first_name_entry.insert(0, student.get('first_name', ''))
            self.middle_name_entry.delete(0, "end")
            self.middle_name_entry.insert(0, student.get('middle_name', ''))
            
            # Set date fields
            dob = student.get('birth_date', '')
            if dob:
                try:
                    from datetime import datetime as dt
                    self.dob_entry.set_date(dt.strptime(str(dob), '%Y-%m-%d').date())
                except:
                    self.dob_entry.set_date(datetime.now().date())
            else:
                self.dob_entry.set_date(datetime.now().date())
            
            self.sex_var.set(student.get('sex', 'MALE'))
            
            shs_date = student.get('shs_admission_date', '')
            if shs_date:
                try:
                    from datetime import datetime as dt
                    self.shs_admission_date_entry.set_date(dt.strptime(str(shs_date), '%Y-%m-%d').date())
                except:
                    self.shs_admission_date_entry.set_date(datetime.now().date())
            else:
                self.shs_admission_date_entry.set_date(datetime.now().date())
        except Exception as e:
            print(f"Error populating personal info: {e}")
    
    def _populate_eligibility_info(self, student):
        """Populate eligibility info fields"""
        try:
            # Eligibility info
            self.hs_completer_var.set("Yes" if student.get('hs_completer') else "No")
            self.hs_gen_ave_entry.delete(0, "end")
            self.hs_gen_ave_entry.insert(0, str(student.get('hs_gen_ave', '')) if student.get('hs_gen_ave') else '')
            
            self.jhs_completer_var.set("Yes" if student.get('jhs_completer') else "No")
            self.jhs_gen_ave_entry.delete(0, "end")
            self.jhs_gen_ave_entry.insert(0, str(student.get('jhs_gen_ave', '')) if student.get('jhs_gen_ave') else '')
            
            # Graduation Completion Date
            grad_date = student.get('grad_completion_date', '')
            if grad_date:
                try:
                    from datetime import datetime as dt
                    self.grad_completion_date_entry.set_date(dt.strptime(str(grad_date), '%Y-%m-%d').date())
                except:
                    self.grad_completion_date_entry.set_date(datetime.now().date())
            else:
                self.grad_completion_date_entry.set_date(datetime.now().date())
            
            self.prev_school_name_entry.delete(0, "end")
            self.prev_school_name_entry.insert(0, student.get('prev_school_name', '') or '')
            self.prev_school_address_entry.delete(0, "end")
            self.prev_school_address_entry.insert(0, student.get('prev_school_address', '') or '')
            
            self.pept_passer_var.set("Yes" if student.get('pept_passer') else "No")
            self.pept_rating_entry.delete(0, "end")
            self.pept_rating_entry.insert(0, str(student.get('pept_rating', '')) if student.get('pept_rating') else '')
            
            self.als_passer_var.set("Yes" if student.get('als_passer') else "No")
            self.als_rating_entry.delete(0, "end")
            self.als_rating_entry.insert(0, str(student.get('als_rating', '')) if student.get('als_rating') else '')
            
            self.als_rating_entry.delete(0, "end")
            self.als_rating_entry.insert(0, str(student.get('als_rating', '')) if student.get('als_rating') else '')
            
            self.others_specify_entry.delete(0, "end")
            self.others_specify_entry.insert(0, student.get('others_specify', '') or '')
            
            # Exam Assessment Date
            exam_date = student.get('exam_assessment_date', '')
            if exam_date:
                try:
                    from datetime import datetime as dt
                    self.exam_assessment_date_entry.set_date(dt.strptime(str(exam_date), '%Y-%m-%d').date())
                except:
                    self.exam_assessment_date_entry.set_date(datetime.now().date())
            else:
                self.exam_assessment_date_entry.set_date(datetime.now().date())
            
            self.clc_name_address_entry.delete(0, "end")
            self.clc_name_address_entry.insert(0, student.get('clc_name_address', '') or '')
        except Exception as e:
            print(f"Error populating eligibility info: {e}")
    
    def go_back(self):
        """Close the edit window and return to search view."""
        try:
            # Destroy the edit window (Toplevel)
            self.parent_window.destroy()
        except:
            pass
        
        # Restore the main application window
        try:
            self.controller.deiconify()
        except:
            pass
    
    def create_input(self, parent, label_text, row):
        ctk.CTkLabel(parent, text=label_text).grid(row=row, column=0, sticky="e", padx=10, pady=5)
        entry = ctk.CTkEntry(parent, width=250)
        entry.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        return entry
    
    def load_available_subjects(self):
        """Load available subjects from the database."""
        try:
            self.available_subjects = self.controller.db_manager.execute_query(
                """SELECT DISTINCT sm.subject_id, sm.subject_name, sm.subject_type 
                   FROM subject_masters sm
                   ORDER BY sm.subject_type, sm.subject_name"""
            ) or []
        except Exception as e:
            print(f"Error loading subjects: {e}")
            self.available_subjects = []
    
    def add_subject_to_edit(self, grade, sem, subject_name, q1_entry, q2_entry, final_entry, position=None, subject_type=None):
        """Add a new subject to the edit form."""
        from tkinter import messagebox
        
        key = f"{grade}_{sem}"
        
        if not subject_name:
            messagebox.showwarning("Incomplete", "Please select a subject.")
            return
        self.sem_dirty = True
        
        try:
            q1 = float(q1_entry.get()) if q1_entry.get() else None
            q2 = float(q2_entry.get()) if q2_entry.get() else None
            final = float(final_entry.get()) if final_entry.get() else None
        except ValueError:
            messagebox.showerror("Invalid Input", "Grades must be numeric.")
            return
        
        if q1 is None and q2 is None and final is None:
            messagebox.showwarning("Incomplete", "Please provide at least one grade.")
            return
        
        # Add to new subjects at chosen position (sequence)
        entry = {
            "subject_name": subject_name,
            "subject_type": subject_type,
            "q1_grade": q1,
            "q2_grade": q2,
            "final_grade": final,
            "sequence": int(position) if position else None
        }

        if position and isinstance(position, int) and position > 0:
            idx = max(0, int(position) - 1)
            self.new_subjects_data[key].insert(idx, entry)
        else:
            self.new_subjects_data[key].append(entry)
        
        # Clear inputs and refresh display
        q1_entry.delete(0, "end")
        q2_entry.delete(0, "end")
        final_entry.delete(0, "end")
        subject_name = ""
        
        self.load_scholastic_records(self.sem_var.get())
    
    def remove_new_subject(self, grade, sem, entry):
        """Remove a newly added subject."""
        key = f"{grade}_{sem}"
        if entry in self.new_subjects_data.get(key, []):
            self.new_subjects_data[key].remove(entry)
            self.sem_dirty = True
            self.load_scholastic_records(self.sem_var.get())
    
    def _on_sem_change(self, sem_choice):
        """Handle dropdown change: cache current edits then load new semester.

        If the current semester has unsaved changes, prompt the user whether to
        save before switching.  The user may cancel the switch.
        """
        if self.current_semester and self.current_semester != sem_choice:
            # if dirty ask user
            if self.sem_dirty:
                from tkinter import messagebox
                res = messagebox.askyesno("Unsaved Changes",
                    f"You have unsaved edits for {self.current_semester}.\n"
                    "Would you like to save them before switching?"
                )
                if res:
                    try:
                        self._save_scholastic()
                    except Exception:
                        # if save failed, abort switch
                        return
            # cache anyway (preserves even if user declines save)
            self._cache_current_semester(self.current_semester)
        self.current_semester = sem_choice
        self.load_scholastic_records(sem_choice)

    def load_scholastic_records(self, semester_choice):
        """Load scholastic records for selected semester."""
        # Parse semester choice
        if "11" in semester_choice:
            grade = 11
        else:
            grade = 12
        
        sem = 1 if "Sem 1" in semester_choice else 2
        key = f"{grade}_{sem}"
        
        # Initialize new subjects dict for this semester if not exists
        if key not in self.new_subjects_data:
            self.new_subjects_data[key] = []
        # If we have cached data for this sem, overlay it on DB results after fetch
        cached = self.semester_cache.get(semester_choice)
        
        
        # Clear previous subjects
        for widget in self.subjects_frame.winfo_children():
            widget.destroy()
        self.scholastic_row_refs.clear()
        
        # Add "Add Subject" section at the top
        # reset dirty flag when we load fresh data
        self.sem_dirty = False
        add_subject_frame = ctk.CTkFrame(self.subjects_frame)
        add_subject_frame.pack(fill="x", padx=5, pady=10)
        
        ctk.CTkLabel(add_subject_frame, text="Add Subject:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        
        subject_menu = SearchableComboBox(add_subject_frame, values=[s.get('subject_name', '') for s in self.available_subjects], width=180)
        subject_menu.pack(side="left", padx=5)
        # initial type picker for add row (updated when name selected)
        type_var = ctk.StringVar(value="")
        type_menu = ctk.CTkOptionMenu(add_subject_frame,
                                       values=["CORE","APPLIED","SPECIALIZED","OTHER_SUBJECTS"],
                                       variable=type_var,
                                       width=120)
        type_menu.pack(side="left", padx=5)
        
        q1_label = "Q3:" if sem == 2 else "Q1:"
        ctk.CTkLabel(add_subject_frame, text=q1_label).pack(side="left", padx=5)
        q1_entry = ctk.CTkEntry(add_subject_frame, width=40)
        q1_entry.pack(side="left", padx=2)
        
        q2_label = "Q4:" if sem == 2 else "Q2:"
        ctk.CTkLabel(add_subject_frame, text=q2_label).pack(side="left", padx=5)
        q2_entry = ctk.CTkEntry(add_subject_frame, width=40)
        q2_entry.pack(side="left", padx=2)
        
        ctk.CTkLabel(add_subject_frame, text="Final:").pack(side="left", padx=5)
        final_entry = ctk.CTkEntry(add_subject_frame, width=40)
        final_entry.pack(side="left", padx=2)
        final_entry.configure(state="disabled")

        # type selector for add section should update when subject name changes
        def add_subject_name_changed(event=None):
            name = subject_menu.get()
            new_type = next((s.get('subject_type') for s in self.available_subjects if s.get('subject_name') == name), None)
            if new_type:
                type_var.set(new_type)
        subject_menu.entry.bind("<KeyRelease>", add_subject_name_changed)
        # ensure dropdown selection also updates type
        subject_menu.command = lambda val: add_subject_name_changed()

        # calculate final grade as user types
        def update_final(event=None):
            try:
                q1_val = float(q1_entry.get()) if q1_entry.get() else 0
                q2_val = float(q2_entry.get()) if q2_entry.get() else 0
                if q1_entry.get() and q2_entry.get():
                    final_grade = (q1_val + q2_val) / 2
                    final_entry.configure(state="normal")
                    final_entry.delete(0, "end")
                    final_entry.insert(0, f"{final_grade:.2f}")
                    final_entry.configure(state="disabled")
            except ValueError:
                pass

        q1_entry.bind("<KeyRelease>", update_final)
        q2_entry.bind("<KeyRelease>", update_final)
        
        # (Add button and position chooser will be created after fetching existing records so positions are correct)
        
        # Fetch scholastic records from database
        try:
            records = self.controller.db_manager.execute_query(
                """SELECT 
                    sr.id AS record_id,
                    sr.school_year,
                    sr.section,
                    st.strand_name,
                    sr.school_name,
                    sr.school_id,
                    sr.adviser,
                    sr.authorized_person,
                    s.id AS subject_row_id,
                    s.sequence AS subject_sequence,
                    s.subject_id,
                    sm.subject_name,
                    sm.subject_code,
                    sm.subject_type,
                    s.q1_grade,
                    s.q2_grade,
                    s.q3_grade,
                    s.q4_grade,
                    s.final_grade,
                    s.action_taken
                FROM scholastic_records sr
                LEFT JOIN subjects s ON sr.id = s.record_id
                LEFT JOIN subject_masters sm ON s.subject_id = sm.subject_id
                LEFT JOIN strands st ON sr.strand_id = st.strand_id
                WHERE sr.student_lrn = %s AND sr.grade_level = %s AND sr.semester = %s
                ORDER BY s.sequence ASC, sm.subject_type, sm.subject_name""",
                (self.student_lrn, grade, sem)
            )
            # overlay cached edits if present
            if cached and cached.get('existing'):
                for rec in records:
                    for ent in cached['existing']:
                        if ent.get('subject_row_id') == rec.get('subject_row_id'):
                            # copy edited grades and type
                            rec['q1_grade'] = ent.get('q1_grade')
                            rec['q2_grade'] = ent.get('q2_grade')
                            rec['final_grade'] = ent.get('final_grade')
                            if ent.get('subject_type'):
                                rec['subject_type'] = ent.get('subject_type')
            # restore new subjects list
            if cached and 'new' in cached:
                self.new_subjects_data[key] = cached['new']
            
            if records and records[0].get('school_year'):
                # Load metadata from first record
                meta = records[0]
                self.scol_school_year_entry.delete(0, "end")
                self.scol_school_year_entry.insert(0, meta.get('school_year', '') or '')
                self.scol_section_entry.delete(0, "end")
                self.scol_section_entry.insert(0, meta.get('section', '') or '')
                self.scol_strand_entry.delete(0, "end")
                self.scol_strand_entry.insert(0, meta.get('strand_name', '') or '')
                self.scol_school_name_entry.delete(0, "end")
                self.scol_school_name_entry.insert(0, meta.get('school_name', '') or '')
                self.scol_school_id_entry.delete(0, "end")
                self.scol_school_id_entry.insert(0, meta.get('school_id', '') or '')
                    # Adviser and Authorized Person
                try:
                    self.scol_adviser_entry.delete(0, "end")
                    self.scol_adviser_entry.insert(0, meta.get('adviser', '') or '')
                except Exception:
                    pass
                try:
                    self.scol_authorized_entry.delete(0, "end")
                    self.scol_authorized_entry.insert(0, meta.get('authorized_person', '') or '')
                except Exception:
                    pass

                # Now that we have existing records, add the position chooser and Add button
                try:
                    existing_sequences = [r.get('subject_sequence') for r in records if r.get('subject_sequence') is not None]
                except Exception:
                    existing_sequences = []
                max_seq = max(existing_sequences) if existing_sequences else 0
                new_key = f"{grade}_{sem}"
                added_count = len(self.new_subjects_data.get(new_key, [])) if new_key in self.new_subjects_data else 0
                total_positions = max_seq + added_count + 1
                pos_values = [str(i) for i in range(1, total_positions + 1)]
                position_var = ctk.StringVar(value=str(total_positions))
                position_menu = ctk.CTkOptionMenu(add_subject_frame, values=pos_values, variable=position_var)
                position_menu.pack(side="left", padx=5)


                ctk.CTkButton(
                    add_subject_frame,
                    text="Add",
                    width=60,
                    command=lambda pv=position_var, tv=type_var: self.add_subject_to_edit(
                        grade, sem, subject_menu.get(), q1_entry, q2_entry, final_entry, int(pv.get()), tv.get()
                    )
                ).pack(side="left", padx=5)
                
                # Load subjects
                for idx, record in enumerate(records):
                    if record.get('subject_name'):
                        subject_frame = ctk.CTkFrame(self.subjects_frame)
                        subject_frame.pack(fill="x", padx=5, pady=5)
                        
                        # Subject info with sequence - editable via combobox
                        seq = record.get('subject_sequence') or ''
                        # combobox for subject name
                        subject_values = [s.get('subject_name', '') for s in self.available_subjects]
                        subject_menu = SearchableComboBox(subject_frame, values=subject_values, width=180)
                        subject_menu.set(record.get('subject_name', ''))
                        subject_menu.pack(side="left", padx=5)
                        
                        # type selector for this row
                        type_var = ctk.StringVar(value=record.get('subject_type') or "")
                        type_menu = ctk.CTkOptionMenu(subject_frame,
                                                       values=["CORE","APPLIED","SPECIALIZED","OTHER_SUBJECTS"],
                                                       variable=type_var,
                                                       width=120)
                        type_menu.pack(side="left", padx=5)
                        # callback for manual type change
                        def make_type_change(sid):
                            def on_type(val):
                                self.scholastic_row_refs[sid]['new_subject_type'] = val
                                self.sem_dirty = True
                            return on_type
                        type_menu.configure(command=make_type_change(record.get('subject_row_id')))

                        # store original subject_id to detect changes later
                        orig_id = record.get('subject_id')
                        
                        # when user selects a different name update row_refs later
                        def make_subject_callback(sid, tvar):
                            def on_change(val):
                                # update id/name
                                new_id = next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == val), None)
                                self.scholastic_row_refs[sid]['new_subject_id'] = new_id
                                self.scholastic_row_refs[sid]['new_subject_name'] = val
                                # update type menu if matching subject found
                                new_type = next((s.get('subject_type') for s in self.available_subjects if s.get('subject_name') == val), None)
                                if new_type is not None:
                                    tvar.set(new_type)
                                    # record potential change as well
                                    self.scholastic_row_refs[sid]['new_subject_type'] = new_type
                                self.sem_dirty = True
                            return on_change
                        # attach callback without using configure (unsupported)
                        subject_menu.command = make_subject_callback(record.get('subject_row_id'), type_var)
                        
                        # Quarter grades based on semester
                        if sem == 1:
                            q1_label = "Q1:"
                            q2_label = "Q2:"
                            q1_val = record.get('q1_grade')
                            q2_val = record.get('q2_grade')
                        else:
                            q1_label = "Q3:"
                            q2_label = "Q4:"
                            q1_val = record.get('q3_grade')
                            q2_val = record.get('q4_grade')
                        
                        ctk.CTkLabel(subject_frame, text=q1_label, width=30).pack(side="left", padx=5)
                        q1_entry = ctk.CTkEntry(subject_frame, width=40)
                        q1_entry.pack(side="left", padx=2)
                        q1_entry.insert(0, str(q1_val) if q1_val else '')
                        
                        ctk.CTkLabel(subject_frame, text=q2_label, width=30).pack(side="left", padx=5)
                        q2_entry = ctk.CTkEntry(subject_frame, width=40)
                        q2_entry.pack(side="left", padx=2)
                        q2_entry.insert(0, str(q2_val) if q2_val else '')
                        
                        ctk.CTkLabel(subject_frame, text="Final:", width=40).pack(side="left", padx=5)
                        final_entry = ctk.CTkEntry(subject_frame, width=40)
                        final_entry.pack(side="left", padx=2)
                        final_entry.insert(0, str(record.get('final_grade')) if record.get('final_grade') else '')
                        final_entry.configure(state="disabled")
                        
                        # Bind Q1 and Q2 entries to auto-calculate final grade
                        def make_update_final(q1, q2, final):
                            def update_final(event=None):
                                try:
                                    q1_val = float(q1.get()) if q1.get() else 0
                                    q2_val = float(q2.get()) if q2.get() else 0
                                    if q1.get() and q2.get():
                                        final_grade = (q1_val + q2_val) / 2
                                        final.configure(state="normal")
                                        final.delete(0, "end")
                                        final.insert(0, f"{final_grade:.2f}")
                                        final.configure(state="disabled")
                                except ValueError:
                                    pass
                                self.sem_dirty = True
                            return update_final
                            def update_final(event=None):
                                try:
                                    q1_val = float(q1.get()) if q1.get() else 0
                                    q2_val = float(q2.get()) if q2.get() else 0
                                    if q1.get() and q2.get():
                                        final_grade = (q1_val + q2_val) / 2
                                        final.configure(state="normal")
                                        final.delete(0, "end")
                                        final.insert(0, f"{final_grade:.2f}")
                                        final.configure(state="disabled")
                                except ValueError:
                                    pass
                            return update_final
                        
                        q1_entry.bind("<KeyRelease>", make_update_final(q1_entry, q2_entry, final_entry))
                        q2_entry.bind("<KeyRelease>", make_update_final(q1_entry, q2_entry, final_entry))
                        
                        # Store references for update by subject_row_id and add delete button
                        subj_row_id = record.get('subject_row_id')
                        if subj_row_id is not None:
                            self.scholastic_row_refs[subj_row_id] = {
                                'q1': q1_entry,
                                'q2': q2_entry,
                                'final': final_entry,
                                'sem': sem,
                                'record_id': record.get('record_id'),
                                'subject_menu': subject_menu,
                                'subject_id': orig_id,
                                'type_var': type_var,
                                'subject_type': record.get('subject_type'),
                                # new_subject_id / new_subject_type will be added by callbacks if changed
                            }
                            ctk.CTkButton(subject_frame, text="Delete", width=80, fg_color="#D32F2F", command=lambda sid=subj_row_id, rid=record.get('record_id'), sseq=seq: self.delete_subject(sid, rid, sseq)).pack(side="right", padx=5)
                
                # Display newly added subjects
                q_label_1 = "Q3:" if sem == 2 else "Q1:"
                q_label_2 = "Q4:" if sem == 2 else "Q2:"
                for new_entry in self.new_subjects_data.get(key, []):
                    new_frame = ctk.CTkFrame(self.subjects_frame)
                    new_frame.pack(fill="x", padx=5, pady=5)
                    
                    seq_label = f"{new_entry.get('sequence')} - " if new_entry.get('sequence') else ""
                    info_text = f"[NEW] {seq_label}{new_entry['subject_name']}"
                    if new_entry.get('subject_type'):
                        info_text += f" ({new_entry['subject_type']})"
                    ctk.CTkLabel(new_frame, text=info_text, fg_color="orange", text_color="black", width=150).pack(side="left", padx=5)
                    
                    ctk.CTkLabel(new_frame, text=q_label_1, width=30).pack(side="left", padx=5)
                    ctk.CTkLabel(new_frame, text=str(new_entry['q1_grade']) if new_entry['q1_grade'] else "-", width=40).pack(side="left", padx=2)
                    
                    ctk.CTkLabel(new_frame, text=q_label_2, width=30).pack(side="left", padx=5)
                    ctk.CTkLabel(new_frame, text=str(new_entry['q2_grade']) if new_entry['q2_grade'] else "-", width=40).pack(side="left", padx=2)
                    
                    ctk.CTkLabel(new_frame, text="Final:", width=40).pack(side="left", padx=5)
                    ctk.CTkLabel(new_frame, text=str(new_entry['final_grade']) if new_entry['final_grade'] else "-", width=40).pack(side="left", padx=2)
                    
                    ctk.CTkButton(new_frame, text="Remove", width=80, command=lambda e=new_entry: self.remove_new_subject(grade, sem, e)).pack(side="right", padx=5)
            else:
                # No records found
                ctk.CTkLabel(self.subjects_frame, text="No scholastic records found for this semester.").pack(padx=10, pady=10)
        except Exception as e:
            print(f"Error loading scholastic records: {e}")
            ctk.CTkLabel(self.subjects_frame, text=f"Error loading records: {e}").pack(padx=10, pady=10)

    def delete_subject(self, subject_row_id, record_id, sequence):
        """Delete a subject row and renumber sequence for remaining subjects."""
        try:
            # Delete the subject row
            self.sem_dirty = True
            self.controller.db_manager.execute_query("DELETE FROM subjects WHERE id = %s", (subject_row_id,))
            # Shift sequences down for subjects with higher sequence
            try:
                seq_val = int(sequence) if sequence not in (None, '', 'None') else None
                if seq_val is not None:
                    self.controller.db_manager.execute_query(
                        "UPDATE subjects SET sequence = sequence - 1 WHERE record_id = %s AND sequence > %s",
                        (record_id, seq_val)
                    )
            except Exception:
                pass
            # Refresh UI
            self.load_scholastic_records(self.sem_var.get())
        except Exception as e:
            print(f"Error deleting subject id {subject_row_id}: {e}")
            messagebox.showerror("Delete Error", f"Error deleting subject: {e}")
    
    def _date_to_str(self, entry):
        """Return string of date unless it's still the initial default."""
        try:
            val = entry.get_date()
        except Exception:
            return None
        if val == getattr(self, 'default_date', None):
            return None
        return str(val)

    def _validate_dates(self):
        """Return list of calendar attributes still at default date.

        Kept for debugging; update routines no longer prevent saving when these
        defaults exist because the values are stored as NULL.
        """
        issues = []
        for attr in [
            'dob_entry',
            'shs_admission_date_entry',
            'grad_completion_date_entry',
            'exam_assessment_date_entry'
        ]:
            entry = getattr(self, attr, None)
            if entry:
                try:
                    if entry.get_date() == getattr(self, 'default_date', None):
                        issues.append(attr)
                except Exception:
                    pass
        return issues

    def update_student(self):
        """Update student information in database."""
        # Calendar entries left at the default date will be stored as NULL.
        # _date_to_str already handles this, so no need to block the update.
        # Collect personal and eligibility data
        data = {
            'lrn': self.lrn_entry.get().strip(),
            'last_name': self.last_name_entry.get().strip(),
            'first_name': self.first_name_entry.get().strip(),
            'middle_name': self.middle_name_entry.get().strip(),
            'birth_date': self._date_to_str(self.dob_entry),
            'sex': self.sex_var.get(),
            'shs_admission_date': self._date_to_str(self.shs_admission_date_entry),
            'hs_completer': 1 if self.hs_completer_var.get() == "Yes" else 0,
            'hs_gen_ave': self.hs_gen_ave_entry.get().strip() or None,
            'jhs_completer': 1 if self.jhs_completer_var.get() == "Yes" else 0,
            'jhs_gen_ave': self.jhs_gen_ave_entry.get().strip() or None,
            'grad_completion_date': self._date_to_str(self.grad_completion_date_entry),
            'prev_school_name': self.prev_school_name_entry.get().strip() or None,
            'prev_school_address': self.prev_school_address_entry.get().strip() or None,
            'pept_passer': 1 if self.pept_passer_var.get() == "Yes" else 0,
            'pept_rating': self.pept_rating_entry.get().strip() or None,
            'als_passer': 1 if self.als_passer_var.get() == "Yes" else 0,
            'als_rating': self.als_rating_entry.get().strip() or None,
            'others_specify': self.others_specify_entry.get().strip() or None,
            'exam_assessment_date': self._date_to_str(self.exam_assessment_date_entry),
            'clc_name_address': self.clc_name_address_entry.get().strip() or None,
            'strand_id': None,
            'shs_gen_ave': self.hs_gen_ave_entry.get().strip() or None,
            'awards_honors': None,
            'shs_graduation_date': None,
        }
        
        model = StudentModel(self.controller.db_manager)
        try:
            # Update scholastic records (grades) first for validation
            self._update_scholastic_records()
            
            # Update student info
            print(f"Updating student {self.loaded_lrn} with data: {data}")
            result = model.update_student(self.loaded_lrn, data)
            print(f"Update result: {result}")
            
            self.msg.configure(text="Student and scholastic records updated successfully!", text_color="green")
            self.loaded_lrn = data['lrn']
        except ValueError:
            # Validation error already handled by _update_scholastic_records
            pass
        except Exception as e:
            print(f"Exception during update: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Update Error", f"Error updating student: {e}")
            self.msg.configure(text="Error updating student", text_color="red")
    
    def _cache_current_semester(self, semester_choice):
        """Store current UI values under the given semester choice.

        Saves both edited existing rows and any new_subjects_data so that
        switching back will restore the unsaved work.  Marks data as cached but
        does not clear dirty flag (caller may reset it after save).
        """
        # parse grade/sem to locate new_subjects_data key
        grade = 11 if "11" in semester_choice else 12
        sem = 1 if "Sem 1" in semester_choice else 2
        grade_key = f"{grade}_{sem}"

        existing = []
        for sid, entries in self.scholastic_row_refs.items():
            try:
                q1 = entries['q1'].get().strip() or None
            except Exception:
                q1 = None
            try:
                q2 = entries['q2'].get().strip() or None
            except Exception:
                q2 = None
            try:
                fin = entries['final'].get().strip() or None
            except Exception:
                fin = None
            existing.append({
                'subject_row_id': sid,
                'subject_id': entries.get('subject_id'),
                'subject_type': entries.get('subject_type'),
                'q1_grade': float(q1) if q1 else None,
                'q2_grade': float(q2) if q2 else None,
                'final_grade': float(fin) if fin else None
            })
        self.semester_cache[semester_choice] = {
            'existing': existing,
            'new': [dict(e) for e in self.new_subjects_data.get(grade_key, [])]
        }

    def _save_scholastic(self):
        """Wrapper invoked by save button or switch prompt.

        Calls _update_scholastic_records and resets dirty flag on success.
        """
        try:
            self._update_scholastic_records()
            self.sem_dirty = False
            from tkinter import messagebox
            messagebox.showinfo("Saved", "Scholastic records updated successfully.")
        except Exception as e:
            # errors are shown by _update_scholastic_records itself
            raise

    def _update_scholastic_records(self):
        """Update scholastic record grades from the form with validation."""
        # Save adviser/authorized person for the currently selected semester
        try:
            # Determine grade level and semester from UI selection
            if "11" in self.sem_var.get():
                grade_level = 11
            else:
                grade_level = 12
            sem = 1 if "Sem 1" in self.sem_var.get() else 2

            adviser_val = self.scol_adviser_entry.get().strip() or None
            authorized_val = self.scol_authorized_entry.get().strip() or None

            # Check if a scholastic_records row exists for this student/grade/sem
            record_rows = self.controller.db_manager.execute_query(
                "SELECT id FROM scholastic_records WHERE student_lrn = %s AND grade_level = %s AND semester = %s",
                (self.student_lrn, grade_level, sem)
            )

            if record_rows:
                record_id = record_rows[0].get('id')
                try:
                    # update adviser/authorized
                    self.controller.db_manager.execute_query(
                        "UPDATE scholastic_records SET adviser = %s, authorized_person = %s WHERE id = %s",
                        (adviser_val, authorized_val, record_id)
                    )
                except Exception as e:
                    print(f"Error updating scholastic_records adviser/authorized: {e}")
                # update other metadata fields as well
                try:
                    strand_name = self.scol_strand_entry.get().strip() or None
                    strand_id_val = None
                    if strand_name:
                        rows = self.controller.db_manager.execute_query(
                            "SELECT strand_id FROM strands WHERE strand_name = %s",
                            (strand_name,)
                        )
                        if rows:
                            strand_id_val = rows[0].get('strand_id')
                    self.controller.db_manager.execute_query(
                        "UPDATE scholastic_records SET school_year=%s, section=%s, strand_id=%s, school_name=%s, school_id=%s WHERE id = %s",
                        (
                            self.scol_school_year_entry.get().strip() or None,
                            self.scol_section_entry.get().strip() or None,
                            strand_id_val,
                            self.scol_school_name_entry.get().strip() or None,
                            self.scol_school_id_entry.get().strip() or None,
                            record_id
                        )
                    )
                except Exception as e:
                    print(f"Error updating scholastic_records metadata: {e}")
            else:
                # No existing record: create a minimal scholastic_records row so adviser/authorized are saved
                try:
                    self.controller.db_manager.execute_query(
                        "INSERT INTO scholastic_records (student_lrn, school_name, school_id, grade_level, school_year, semester, section, adviser, authorized_person) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        (
                            self.student_lrn,
                            self.scol_school_name_entry.get().strip() or None,
                            self.scol_school_id_entry.get().strip() or None,
                            grade_level,
                            self.scol_school_year_entry.get().strip() or None,
                            sem,
                            self.scol_section_entry.get().strip() or None,
                            adviser_val,
                            authorized_val
                        )
                    )
                except Exception as e:
                    print(f"Error inserting scholastic_records for adviser/authorized: {e}")
        except Exception as e:
            print(f"Error saving adviser/authorized: {e}")

        # First, validate that at least one grade is provided for each subject
        empty_subjects = []
        
        for subj_row_id, entries in self.scholastic_row_refs.items():
            q1_val = entries['q1'].get().strip()
            q2_val = entries['q2'].get().strip()
            final_val = entries['final'].get().strip()

            # Check if all grades are empty for this subject
            if not q1_val and not q2_val and not final_val:
                # Get subject name for error message via subjects -> subject_masters
                try:
                    rows = self.controller.db_manager.execute_query(
                        "SELECT subject_id FROM subjects WHERE id = %s",
                        (subj_row_id,)
                    )
                    subject_id = rows[0].get('subject_id') if rows else None
                    if subject_id:
                        rows2 = self.controller.db_manager.execute_query(
                            "SELECT subject_name FROM subject_masters WHERE subject_id = %s",
                            (subject_id,)
                        )
                        subject_name = rows2[0].get('subject_name') if rows2 else f"Subject {subject_id}"
                    else:
                        subject_name = f"Subject {subj_row_id}"
                except:
                    subject_name = f"Subject {subj_row_id}"
                empty_subjects.append(subject_name)
        
        # If any subjects have no grades, show error and prevent save
        if empty_subjects:
            error_msg = "Please provide at least one grade for each subject:\n\n" + "\n".join(empty_subjects)
            messagebox.showerror("Grade Validation Error", error_msg)
            self.msg.configure(text="Save failed: Missing grades", text_color="red")
            raise ValueError("All subjects must have at least one grade")
        
        # Validation passed, proceed with update
        for subj_row_id, entries in self.scholastic_row_refs.items():
            q1_val = entries['q1'].get().strip()
            q2_val = entries['q2'].get().strip()
            final_val = entries['final'].get().strip()
            sem = entries['sem']
            
            # Build update query for grades
            updates = []
            try:
                if q1_val:
                    q1_float = float(q1_val)
                    if q1_float < 0 or q1_float > 100:
                        raise ValueError(f"Grade must be between 0 and 100 for Subject {subject_id}")
                    if sem == 1:
                        updates.append(f"q1_grade = {q1_float}")
                    else:
                        updates.append(f"q3_grade = {q1_float}")
                
                if q2_val:
                    q2_float = float(q2_val)
                    if q2_float < 0 or q2_float > 100:
                        raise ValueError(f"Grade must be between 0 and 100 for Subject {subject_id}")
                    if sem == 1:
                        updates.append(f"q2_grade = {q2_float}")
                    else:
                        updates.append(f"q4_grade = {q2_float}")
                
                if final_val:
                    final_float = float(final_val)
                    if final_float < 0 or final_float > 100:
                        raise ValueError(f"Final grade must be between 0 and 100 for Subject {subject_id}")
                    updates.append(f"final_grade = {final_float}")
                
                if updates:
                    query = f"UPDATE subjects SET {', '.join(updates)} WHERE id = %s"
                    self.controller.db_manager.execute_query(query, (subj_row_id,))
                    print(f"Updated subject row {subj_row_id}: {', '.join(updates)}")
                # also update subject_id if user changed the name
                new_id = entries.get('new_subject_id')
                if new_id is not None and new_id != entries.get('subject_id'):
                    try:
                        self.controller.db_manager.execute_query(
                            "UPDATE subjects SET subject_id = %s WHERE id = %s",
                            (new_id, subj_row_id)
                        )
                        print(f"Changed subject_id for row {subj_row_id} to {new_id}")
                        # update cached id so future edits compare correctly
                        entries['subject_id'] = new_id
                        entries.pop('new_subject_id', None)
                        # also adjust type because master may change
                        entries['subject_type'] = next((s.get('subject_type') for s in self.available_subjects if s.get('subject_id') == new_id), entries.get('subject_type'))
                    except Exception as e:
                        print(f"Failed updating subject for row {subj_row_id}: {e}")
                # update subject_type if changed
                new_type = entries.get('new_subject_type')
                if new_type and new_type != entries.get('subject_type'):
                    # we update the master so all records reflect change
                    master_id = entries.get('subject_id')
                    try:
                        self.controller.db_manager.execute_query(
                            "UPDATE subject_masters SET subject_type = %s WHERE subject_id = %s",
                            (new_type, master_id)
                        )
                        print(f"Updated subject_type for master {master_id} to {new_type}")
                        entries['subject_type'] = new_type
                        entries.pop('new_subject_type', None)
                    except Exception as e:
                        print(f"Failed updating subject_type for master {master_id}: {e}")
            except ValueError as e:
                messagebox.showerror("Grade Format Error", str(e))
                self.msg.configure(text="Error: Invalid grade format", text_color="red")
                raise
        
        # Save newly added subjects to database
        for key, new_subjects in self.new_subjects_data.items():
            if new_subjects:
                grade_level, sem = int(key.split("_")[0]), int(key.split("_")[1])
                for new_entry in new_subjects:
                    try:
                        # Get subject_id from subject_name
                        subject_rows = self.controller.db_manager.execute_query(
                            "SELECT subject_id FROM subject_masters WHERE subject_name = %s",
                            (new_entry['subject_name'],)
                        )
                        if not subject_rows:
                            continue
                        
                        subject_id = subject_rows[0].get('subject_id')
                        # if user changed the type before adding, update master
                        new_type = new_entry.get('subject_type')
                        if new_type:
                            try:
                                self.controller.db_manager.execute_query(
                                    "UPDATE subject_masters SET subject_type = %s WHERE subject_id = %s",
                                    (new_type, subject_id)
                                )
                                print(f"Updated master type for subject {subject_id} to {new_type}")
                            except Exception as e:
                                print(f"Failed updating master type for new subject {subject_id}: {e}")
                        
                        # Get or create scholastic record
                        record_rows = self.controller.db_manager.execute_query(
                            "SELECT id FROM scholastic_records WHERE student_lrn = %s AND grade_level = %s AND semester = %s",
                            (self.student_lrn, grade_level, sem)
                        )
                        
                        if record_rows:
                            record_id = record_rows[0].get('id')
                            # Insert new subject grade with sequence (shift existing sequences if needed)
                            q1 = new_entry.get('q1_grade')
                            q2 = new_entry.get('q2_grade')
                            final = new_entry.get('final_grade')
                            seq = new_entry.get('sequence')

                            try:
                                if seq and int(seq) > 0:
                                    # shift existing sequences to make room
                                    try:
                                        self.controller.db_manager.execute_query(
                                            "UPDATE subjects SET sequence = sequence + 1 WHERE record_id = %s AND sequence >= %s",
                                            (record_id, int(seq))
                                        )
                                    except Exception:
                                        pass
                                if sem == 1:
                                    query = "INSERT INTO subjects (record_id, subject_id, sequence, q1_grade, q2_grade, final_grade) VALUES (%s, %s, %s, %s, %s, %s)"
                                    params = (record_id, subject_id, seq, q1, q2, final)
                                else:
                                    query = "INSERT INTO subjects (record_id, subject_id, sequence, q3_grade, q4_grade, final_grade) VALUES (%s, %s, %s, %s, %s, %s)"
                                    params = (record_id, subject_id, seq, q1, q2, final)

                                self.controller.db_manager.execute_query(query, params)
                                print(f"Inserted new subject {new_entry['subject_name']} for grade {grade_level} sem {sem} at sequence {seq}")
                            except Exception as e:
                                print(f"Error inserting new subject {new_entry.get('subject_name')}: {e}")
                    except Exception as e:
                        print(f"Error saving new subject: {e}")
                        raise
