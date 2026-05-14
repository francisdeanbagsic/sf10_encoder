import customtkinter as ctk
from tkcalendar import DateEntry
from datetime import datetime
from .scrollable_combobox import ScrollableComboBox, SearchableComboBox

class StudentForm(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.scholastic_data = {}  # Store semester grades: {grade_level_semester: [{subject_id, q1, q2, final}, ...]}}
        self.remedial_data = []  # Store remedial records
        self.available_subjects = []  # Cache of curriculum subjects
        self.strand_map = {}
        self.strands = []  # List of available strands
        self.semester_meta = {}  # Store metadata: {grade_level_semester: {strand_id, grade_level, school_name, school_id}}

        # Title
        self.label = ctk.CTkLabel(self, text="Student Information", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.pack(pady=10)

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
        # store current date so we can detect when the user hasn't changed a DateEntry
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

        # Eligibility Type Selection (Mutually Exclusive)
        ctk.CTkLabel(eligibility_tab, text="Eligibility Method:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(10, 5))
        
        self.eligibility_var = ctk.StringVar(value="None")
        eligibility_options = ["None", "High School Graduate", "Junior High School Graduate", "PEPT Passer", "ALS Passer"]
        self.eligibility_menu = ctk.CTkOptionMenu(
            eligibility_tab,
            values=eligibility_options,
            variable=self.eligibility_var,
            command=self._on_eligibility_change
        )
        self.eligibility_menu.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
        
        # Dynamic Score Field (Label and Entry change based on selection)
        self.score_label = ctk.CTkLabel(eligibility_tab, text="General Average:")
        self.score_label.grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.score_entry = ctk.CTkEntry(eligibility_tab, width=250)
        self.score_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        # Graduation Completion Date
        ctk.CTkLabel(eligibility_tab, text="Graduation Completion Date:").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self.grad_completion_date_entry = DateEntry(eligibility_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.grad_completion_date_entry.grid(row=3, column=1, sticky="w", padx=10, pady=5)
        
        self.prev_school_name_entry = self.create_input(eligibility_tab, "Previous School Name:", 4)
        self.prev_school_address_entry = self.create_input(eligibility_tab, "Previous School Address:", 5)
        
        self.others_specify_entry = self.create_input(eligibility_tab, "Others Specify:", 6)
        
        # Exam Assessment Date
        ctk.CTkLabel(eligibility_tab, text="Exam Assessment Date:").grid(row=7, column=0, sticky="e", padx=10, pady=5)
        self.exam_assessment_date_entry = DateEntry(eligibility_tab, width=12, background='darkblue', foreground='white', borderwidth=2, year=self.default_date.year, month=self.default_date.month, day=self.default_date.day)
        self.exam_assessment_date_entry.grid(row=7, column=1, sticky="w", padx=10, pady=5)
        self.clc_name_address_entry = self.create_input(eligibility_tab, "CLC Name & Address:", 8)
        self.clc_name_address_entry = self.create_input(eligibility_tab, "CLC Name & Address:", 8)
        
        # Store internal state for compatibility with database
        self.hs_completer_var = ctk.StringVar(value="No")
        self.jhs_completer_var = ctk.StringVar(value="No")
        self.pept_passer_var = ctk.StringVar(value="No")
        self.als_passer_var = ctk.StringVar(value="No")

        # === SCHOLASTIC RECORDS TAB ===
        scholastic_tab = self.tabview.tab("Scholastic Records")
        scholastic_tab.grid_columnconfigure(0, weight=1)
        scholastic_tab.grid_rowconfigure(1, weight=1)

        # Curriculum Year selection (for subject lists)
        ctk.CTkLabel(scholastic_tab, text="Curriculum Year (for Subjects):").grid(row=0, column=0, sticky="e", padx=10, pady=5)
        self.curr_year_var = ctk.StringVar(value="")
        self.curr_year_menu = ctk.CTkOptionMenu(scholastic_tab, variable=self.curr_year_var, values=[], command=self.on_year_changed)
        self.curr_year_menu.grid(row=0, column=1, sticky="w", padx=10, pady=5)

        # Scrollable frame for semesters
        self.scholastic_frame = ctk.CTkScrollableFrame(scholastic_tab)
        self.scholastic_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        self.scholastic_frame.grid_columnconfigure(0, weight=1)

        # Build semester sections
        self.semester_list_refs = {}
        self.scholastic_data = {}
        self.remedial_data = []
        self.available_subjects = []
        self.curr_year_map = {}

        # Save Button
        self.save_btn = ctk.CTkButton(self, text="Save Student",  fg_color="green", text_color="white", command=self.save_student)
        self.save_btn.pack(pady=20)

        self.msg = ctk.CTkLabel(self, text="", text_color="green")
        self.msg.pack()

        # Load available curriculum years, subjects, and strands FIRST
        self.load_curriculum_years()
        self.load_strands()
        
        # NOW build semester sections (after strands are loaded)
        self.build_semester_sections()

    def create_input(self, parent, label_text, row):
        ctk.CTkLabel(parent, text=label_text).grid(row=row, column=0, sticky="e", padx=10, pady=5)
        entry = ctk.CTkEntry(parent, width=250)
        entry.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        return entry
    
    def _on_eligibility_change(self, selected):
        """Handle eligibility type change - update label and clear field."""
        if selected == "High School Graduate":
            self.score_label.configure(text="General Average:")
        elif selected == "Junior High School Graduate":
            self.score_label.configure(text="General Average:")
        elif selected == "PEPT Passer":
            self.score_label.configure(text="Rating:")
        elif selected == "ALS Passer":
            self.score_label.configure(text="Rating:")
        
        # Clear the score field when eligibility type changes
        self.score_entry.delete(0, "end")

    def load_curriculum_years(self):
        """Fetch curriculum years from database and populate dropdown."""
        try:
            rows = self.controller.db_manager.execute_query("SELECT curriculum_year_id, year FROM curriculum_years ORDER BY curriculum_year_id DESC")
            # print("DEBUG: load_curriculum_years rows=", rows)
            if rows:
                self.curr_year_map = {r.get('year'): r.get('curriculum_year_id') for r in rows}
                names = list(self.curr_year_map.keys())
                self.curr_year_menu.configure(values=names)
                if names:
                    try:
                        self.curr_year_menu.set(names[0])
                        try:
                            self.on_year_changed(names[0])
                        except Exception:
                            pass
                    except Exception:
                        pass
            else:
                self.curr_year_menu.configure(values=[])
        except Exception as e:
            print(f"Error loading curriculum years: {e}")

    def load_strands(self):
        """Fetch strands from database."""
        try:
            rows = self.controller.db_manager.execute_query("SELECT strand_id, strand_name FROM strands ORDER BY strand_name")
            print("DEBUG: load_strands rows=", rows)
            self.strands = rows if rows else []
            print(f"DEBUG: Loaded {len(self.strands)} strands")
            for strand in self.strands:
                self.strand_map[strand.get('strand_name')] = strand.get('strand_id')
            # print("DEBUG: strand_map=", self.strand_map)
            # Update all strand comboboxes with loaded data
            self.refresh_all_strand_menus()
        except Exception as e:
            print(f"Error loading strands: {e}")
            import traceback
            traceback.print_exc()
            self.strands = []

    def refresh_all_strand_menus(self):
        """Update all semester strand comboboxes with loaded strands."""
        strand_names = [s.get('strand_name', '') for s in self.strands]
        # print(f"DEBUG: refresh_all_strand_menus - strand_names={strand_names}")
        for key, combo in self.semester_list_refs.items():
            if "strand" in key and isinstance(combo, ctk.CTkComboBox):
                try:
                    combo.configure(values=strand_names)
                    if strand_names:
                        combo.set(strand_names[0])
                    # print(f"DEBUG: Updated strand combobox {key} with {len(strand_names)} strands")
                except Exception as e:
                    print(f"Error configuring strand combo box {key}: {e}")

    def on_year_changed(self, choice):
        """Load curriculum subjects when a curriculum year is selected."""
        try:
            year_id = self.curr_year_map.get(choice)
            if year_id:
                rows = self.controller.db_manager.execute_query(
                    """SELECT cs.subject_id, sm.subject_name, sm.subject_code, sm.subject_type 
                       FROM curriculum_subjects cs
                       JOIN subject_masters sm ON cs.subject_id = sm.subject_id
                       WHERE cs.curriculum_year_id = %s
                       ORDER BY sm.subject_name""",
                    (year_id,)
                )
                # print("DEBUG: on_year_changed rows=", rows)
                self.available_subjects = rows if rows else []
                self.refresh_all_semester_menus()
        except Exception as e:
            print(f"Error loading subjects: {e}")

    def refresh_all_semester_menus(self):
        """Update all semester subject dropdowns with new subjects (excluding strand comboboxes)."""
        subject_names = [s.get('subject_name', '') for s in self.available_subjects]
        for key, menu in self.semester_list_refs.items():
            # Only update subject menus, not strand menus
            if (isinstance(menu, ctk.CTkComboBox) or isinstance(menu, ScrollableComboBox) or isinstance(menu, SearchableComboBox)) and "strand" not in key:
                try:
                    menu.configure(values=subject_names)
                    if subject_names:
                        menu.set(subject_names[0])
                    else:
                        try:
                            menu.set("")
                        except Exception:
                            pass
                except Exception as e:
                    print(f"Error configuring combo box {key}: {e}")

    def build_semester_sections(self):
        """Build UI sections for each semester (SHS 11 & 12, 2 semesters each)."""
        row = 0
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                self.create_semester_section(self.scholastic_frame, grade_level, semester, row)
                row += 1


    def create_semester_section(self, parent, grade_level, semester, row):
        """Create a section for a single semester."""
        frame = ctk.CTkFrame(parent)
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        header = ctk.CTkLabel(frame, text=f"SHS Grade {grade_level} -  {semester}", font=ctk.CTkFont(size=12, weight="bold"))
        header.grid(row=0, column=0, sticky="w", padx=10, pady=5)

        # Metadata frame for strand, grade_level, school_name, school_id, school_year, section
        meta_frame = ctk.CTkFrame(frame)
        meta_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        meta_frame.grid_columnconfigure(1, weight=1)
        meta_frame.grid_columnconfigure(3, weight=1)
        meta_frame.grid_columnconfigure(5, weight=1)
        meta_frame.grid_columnconfigure(7, weight=1)

        # Row 0: Strand, Grade Level, School Name
        ctk.CTkLabel(meta_frame, text="Strand:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        strand_names = [s.get('strand_name', '') for s in self.strands]
        strand_combo = ctk.CTkComboBox(meta_frame, values=strand_names, state="readonly")
        if strand_names:
            strand_combo.set(strand_names[0])
        strand_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_strand"] = strand_combo

        ctk.CTkLabel(meta_frame, text="Grade Level:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
        grade_entry = ctk.CTkEntry(meta_frame, width=60)
        grade_entry.insert(0, str(grade_level))
        grade_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_grade"] = grade_entry

        ctk.CTkLabel(meta_frame, text="School Name:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
        school_name_entry = ctk.CTkEntry(meta_frame, width=150)
        school_name_entry.grid(row=0, column=5, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_school_name"] = school_name_entry

        ctk.CTkLabel(meta_frame, text="School ID:").grid(row=0, column=6, sticky="e", padx=5, pady=5)
        school_id_entry = ctk.CTkEntry(meta_frame, width=80)
        school_id_entry.grid(row=0, column=7, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_school_id"] = school_id_entry

        # Row 1: School Year, Section, Adviser, Authorized Person
        ctk.CTkLabel(meta_frame, text="School Year:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        school_year_entry = ctk.CTkEntry(meta_frame, width=100)
        school_year_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_school_year"] = school_year_entry

        ctk.CTkLabel(meta_frame, text="Section:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
        section_entry = ctk.CTkEntry(meta_frame, width=100)
        section_entry.grid(row=1, column=3, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_section"] = section_entry

        ctk.CTkLabel(meta_frame, text="Adviser:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
        adviser_entry = ctk.CTkEntry(meta_frame, width=150)
        adviser_entry.grid(row=1, column=5, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_adviser"] = adviser_entry

        ctk.CTkLabel(meta_frame, text="Authorized Person:").grid(row=1, column=6, sticky="e", padx=5, pady=5)
        authorized_entry = ctk.CTkEntry(meta_frame, width=150)
        authorized_entry.grid(row=1, column=7, sticky="ew", padx=5, pady=5)
        self.semester_list_refs[f"{grade_level}_{semester}_authorized_person"] = authorized_entry

        input_frame = ctk.CTkFrame(frame)
        input_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        input_frame.grid_columnconfigure(1, weight=1)

        # Header for grades input
        ctk.CTkLabel(input_frame, text="Add Subject Grades", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=11, sticky="w", padx=5, pady=(5,10))

        ctk.CTkLabel(input_frame, text="Subject:").grid(row=1, column=0, sticky="e", padx=5)
        subject_menu = SearchableComboBox(input_frame, values=[s.get('subject_name', '') for s in self.available_subjects], width=300)
        subject_menu.grid(row=1, column=1, sticky="ew", padx=5)
        self.semester_list_refs[f"{grade_level}_{semester}_menu"] = subject_menu
        # Type dropdown for new subject row
        type_var = ctk.StringVar(value="")
        type_menu = ctk.CTkOptionMenu(input_frame, values=["CORE","APPLIED","SPECIALIZED","OTHER_SUBJECTS"], variable=type_var, width=120)
        type_menu.grid(row=1, column=2, sticky="w", padx=5)
        # when subject name selected, update type automatically
        def add_name_changed(val):
            new_type = next((s.get('subject_type') for s in self.available_subjects if s.get('subject_name') == val), None)
            if new_type:
                type_var.set(new_type)
        subject_menu.command = add_name_changed

        # Display Quarter 1/Quarter 2 for semester 1, Quarter 3/Quarter 4 for semester 2
        q_label_1 = "Quarter 3:" if semester == 2 else "Quarter 1:"
        q_label_2 = "Quarter 4:" if semester == 2 else "Quarter 2:"
        
        ctk.CTkLabel(input_frame, text=q_label_1).grid(row=1, column=2, sticky="e", padx=5)
        q1_entry = ctk.CTkEntry(input_frame, width=60, placeholder_text="0.00")
        q1_entry.grid(row=1, column=3, padx=5)

        ctk.CTkLabel(input_frame, text=q_label_2).grid(row=1, column=4, sticky="e", padx=5)
        q2_entry = ctk.CTkEntry(input_frame, width=60, placeholder_text="0.00")
        q2_entry.grid(row=1, column=5, padx=5)

        ctk.CTkLabel(input_frame, text="Final Grade:").grid(row=1, column=6, sticky="e", padx=5)
        final_entry = ctk.CTkEntry(input_frame, width=60, placeholder_text="Auto")
        final_entry.grid(row=1, column=7, padx=5)
        final_entry.configure(state="disabled")
        
        # Note about auto-calculation
        ctk.CTkLabel(input_frame, text="(Auto-calculated as average)", font=ctk.CTkFont(size=10)).grid(row=2, column=6, columnspan=2, sticky="w", padx=5, pady=(0,5))
        
        # Bind Q1 and Q2 entries to auto-calculate final grade
        def update_final(event=None):
            try:
                q1_val = float(q1_entry.get()) if q1_entry.get() else 0
                q2_val = float(q2_entry.get()) if q2_entry.get() else 0
                # Validate grades are between 0 and 100
                if q1_entry.get() and (q1_val < 0 or q1_val > 100):
                    q1_entry.configure(border_color="red", border_width=2)
                    final_entry.configure(state="normal")
                    final_entry.delete(0, "end")
                    final_entry.configure(state="disabled")
                    return
                else:
                    q1_entry.configure(border_color="#979DA2", border_width=1)
                if q2_entry.get() and (q2_val < 0 or q2_val > 100):
                    q2_entry.configure(border_color="red", border_width=2)
                    final_entry.configure(state="normal")
                    final_entry.delete(0, "end")
                    final_entry.configure(state="disabled")
                    return
                else:
                    q2_entry.configure(border_color="#979DA2", border_width=1)
                if q1_entry.get() and q2_entry.get():
                    final_grade = (q1_val + q2_val) / 2
                    final_entry.configure(state="normal")
                    final_entry.delete(0, "end")
                    final_entry.insert(0, f"{final_grade:.2f}")
                    final_entry.configure(state="disabled")
            except ValueError:
                # If not a number, highlight
                if q1_entry.get():
                    q1_entry.configure(border_color="red", border_width=2)
                else:
                    q1_entry.configure(border_color="#979DA2", border_width=1)
                if q2_entry.get():
                    q2_entry.configure(border_color="red", border_width=2)
                else:
                    q2_entry.configure(border_color="#979DA2", border_width=1)
                final_entry.configure(state="normal")
                final_entry.delete(0, "end")
                final_entry.configure(state="disabled")
        
        q1_entry.bind("<KeyRelease>", update_final)
        q2_entry.bind("<KeyRelease>", update_final)

        ctk.CTkLabel(input_frame, text="Status:").grid(row=1, column=8, sticky="e", padx=5)
        action_var = ctk.StringVar(value="PASSED")
        action_menu = ctk.CTkOptionMenu(input_frame, variable=action_var, values=["PASSED", "FAILED", "INCOMPLETE"])
        action_menu.grid(row=1, column=9, padx=5)

        add_btn = ctk.CTkButton(   
            input_frame, text="+", width=40,    fg_color="green", text_color="white",
            command=lambda: self.add_subject_to_semester(
                grade_level, semester, subject_menu, q1_entry, q2_entry, final_entry, action_var, list_frame, type_var.get()
            )
        )
        add_btn.grid(row=1, column=10, padx=5)

        list_frame = ctk.CTkScrollableFrame(frame)
        list_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
        list_frame.grid_columnconfigure(0, weight=1)
        
        key = f"{grade_level}_{semester}"
        if key not in self.scholastic_data:
            self.scholastic_data[key] = []
        if key not in self.semester_meta:
            self.semester_meta[key] = {
                "strand_id": None,
                "grade_level": grade_level,
                "school_name": "",
                "school_id": "",
                "school_year": "",
                "section": "",
                "adviser": "",
                "authorized_person": ""
            }

        self.semester_list_refs[f"{grade_level}_{semester}_list"] = list_frame

        # Add remedial inputs specific to this semester (keeps remedials per-semester)
        remedial_frame = ctk.CTkFrame(frame)
        remedial_frame.grid(row=5, column=0, sticky="ew", padx=10, pady=5)
        remedial_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(remedial_frame, text="Remedial Subject:").grid(row=0, column=0, sticky="e", padx=5)
        remedial_subject_menu = ScrollableComboBox(remedial_frame, values=[s.get('subject_name', '') for s in self.available_subjects], width=300)
        remedial_subject_menu.grid(row=0, column=1, sticky="ew", padx=5)
        self.semester_list_refs[f"{grade_level}_{semester}_remedial_menu"] = remedial_subject_menu

        ctk.CTkLabel(remedial_frame, text="Conducted From:").grid(row=0, column=2, sticky="e", padx=5)
        from tkcalendar import DateEntry
        conducted_from_entry = DateEntry(remedial_frame, width=12, background='darkblue', foreground='white', borderwidth=2, year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        conducted_from_entry.grid(row=0, column=3, sticky="w", padx=5)
        self.semester_list_refs[f"{grade_level}_{semester}_conducted_from"] = conducted_from_entry

        ctk.CTkLabel(remedial_frame, text="Conducted To:").grid(row=0, column=4, sticky="e", padx=5)
        conducted_to_entry = DateEntry(remedial_frame, width=12, background='darkblue', foreground='white', borderwidth=2, year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        conducted_to_entry.grid(row=0, column=5, sticky="w", padx=5)
        self.semester_list_refs[f"{grade_level}_{semester}_conducted_to"] = conducted_to_entry

        ctk.CTkLabel(remedial_frame, text="Sem Final:").grid(row=0, column=6, sticky="e", padx=5)
        rem_sem_entry = ctk.CTkEntry(remedial_frame, width=60)
        rem_sem_entry.grid(row=0, column=7, padx=5)

        ctk.CTkLabel(remedial_frame, text="Remedial Mark:").grid(row=0, column=8, sticky="e", padx=5)
        rem_mark_entry = ctk.CTkEntry(remedial_frame, width=60)
        rem_mark_entry.grid(row=0, column=9, padx=5)

        # ctk.CTkLabel(remedial_frame, text="Recomputed:").grid(row=0, column=10, sticky="e", padx=5)
        # rem_recomp_entry = ctk.CTkEntry(remedial_frame, width=60)
        # rem_recomp_entry.grid(row=0, column=11, padx=5)

        # rem_action_var = ctk.StringVar(value="PASSED")
        # rem_action_menu = ctk.CTkOptionMenu(remedial_frame, variable=rem_action_var, values=["PASSED", "FAILED"])
        # rem_action_menu.grid(row=0, column=12, padx=5)

        # Create remedial list frame before the button lambda
        remedial_list_frame = ctk.CTkFrame(frame)
        remedial_list_frame.grid(row=6, column=0, sticky="ew", padx=10, pady=5)
        remedial_list_frame.grid_columnconfigure(0, weight=1)

        add_remedial_btn = ctk.CTkButton(
            remedial_frame, text="+", width=40,  fg_color="green", text_color="white",
            command=lambda: self.add_remedial(remedial_subject_menu, conducted_from_entry, conducted_to_entry, rem_sem_entry, rem_mark_entry,  remedial_list_frame, grade_level, semester)
        )
        add_remedial_btn.grid(row=0, column=13, padx=5)
        
        try:
            remedial_list_frame.configure(height=110)
            remedial_list_frame.grid_propagate(False)
        except Exception:
            pass
        self.semester_list_refs[f"{grade_level}_{semester}_remedial_list"] = remedial_list_frame

    def add_subject_to_semester(self, grade_level, semester, subject_var, q1_entry, q2_entry, final_entry, action_var, list_frame, subject_type=None):
        """Add a subject grade entry to a semester.

        subject_type may be provided by the UI and is stored alongside the entry so
        it can be edited later or applied to the master record during save.
        """
        key = f"{grade_level}_{semester}"
        
        # Update semester metadata from form fields
        strand_var = self.semester_list_refs.get(f"{grade_level}_{semester}_strand")
        school_name_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_school_name")
        school_id_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_school_id")
        school_year_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_school_year")
        section_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_section")
        adviser_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_adviser")
        authorized_entry = self.semester_list_refs.get(f"{grade_level}_{semester}_authorized_person")
        
        if strand_var:
            strand_name = strand_var.get()
            self.semester_meta[key]["strand_id"] = self.strand_map.get(strand_name)
        
        if school_name_entry:
            self.semester_meta[key]["school_name"] = school_name_entry.get()
        
        if school_id_entry:
            self.semester_meta[key]["school_id"] = school_id_entry.get()
        
        if school_year_entry:
            self.semester_meta[key]["school_year"] = school_year_entry.get()
        
        if section_entry:
            self.semester_meta[key]["section"] = section_entry.get()
        
        if adviser_entry:
            self.semester_meta[key]["adviser"] = adviser_entry.get()
        
        if authorized_entry:
            self.semester_meta[key]["authorized_person"] = authorized_entry.get()
        
        subject_name = subject_var.get().strip()
        if not subject_name:
            self.msg.configure(text="Select a subject.", text_color="red")
            return

        subject_id = next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == subject_name), None)
        if not subject_id:
            self.msg.configure(text="Subject not found.", text_color="red")
            return

        try:
            q1 = float(q1_entry.get()) if q1_entry.get() else None
            q2 = float(q2_entry.get()) if q2_entry.get() else None
            final = float(final_entry.get()) if final_entry.get() else None
        except ValueError:
            self.msg.configure(text="Grades must be numeric.", text_color="red")
            return

        entry = {
            "subject_id": subject_id,
            "subject_name": subject_name,
            "subject_type": subject_type,
            "q1_grade": q1,
            "q2_grade": q2,
            "final_grade": final,
            "action_taken": action_var.get()
        }
        
        self.scholastic_data[key].append(entry)
        self.msg.configure(text="Subject added.", text_color="green")
        q1_entry.delete(0, "end")
        q2_entry.delete(0, "end")
        final_entry.delete(0, "end")
        self.refresh_semester_list(grade_level, semester, list_frame)

    def refresh_semester_list(self, grade_level, semester, list_frame):
        """Refresh the display of subjects for a semester."""
        for widget in list_frame.winfo_children():
            widget.destroy()

        key = f"{grade_level}_{semester}"
        # Use Quarter 3/Quarter 4 for semester 2, Quarter 1/Quarter 2 for semester 1
        q_label_1 = "Quarter 3" if semester == 2 else "Quarter 1"
        q_label_2 = "Quarter 4" if semester == 2 else "Quarter 2"
        
        # Add headers with fixed widths for alignment
        header_frame = ctk.CTkFrame(list_frame)
        header_frame.pack(fill="x", padx=5, pady=2)
        ctk.CTkLabel(header_frame, text="Subject", font=ctk.CTkFont(weight="bold"), width=210).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Type", font=ctk.CTkFont(weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text=q_label_1, font=ctk.CTkFont(weight="bold"), width=80).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text=q_label_2, font=ctk.CTkFont(weight="bold"), width=80).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Final", font=ctk.CTkFont(weight="bold"), width=80).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Status", font=ctk.CTkFont(weight="bold"), width=80).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Action", font=ctk.CTkFont(weight="bold"), width=70).pack(side="left", padx=5)
        
        for entry in self.scholastic_data.get(key, []):
            row_frame = ctk.CTkFrame(list_frame)
            row_frame.pack(fill="x", padx=5, pady=2)
            
            # Editable subject combobox - use command parameter to avoid rendering issues
            subject_combo = SearchableComboBox(row_frame, values=[s.get('subject_name', '') for s in self.available_subjects], width=210, command=lambda value, ent=entry: self.update_subject_from_combo_value(value, ent))
            subject_combo.set(entry['subject_name'])
            subject_combo.pack(side="left", padx=5)
            # type menu for existing entry
            type_var = ctk.StringVar(value=entry.get('subject_type',''))
            type_menu = ctk.CTkOptionMenu(row_frame, values=["CORE","APPLIED","SPECIALIZED","OTHER_SUBJECTS"], variable=type_var, width=120)
            type_menu.pack(side="left", padx=5)
            def type_changed(val, ent=entry):
                ent['subject_type'] = val
            type_menu.configure(command=type_changed)
            
            # Editable Q1 entry
            q1_entry = ctk.CTkEntry(row_frame, width=80, placeholder_text="0.00")
            q1_entry.insert(0, str(entry['q1_grade']) if entry['q1_grade'] is not None else "")
            q1_entry.pack(side="left", padx=5)
            q1_entry.bind("<KeyRelease>", lambda e, ent=entry, q1=q1_entry: self.update_q1_from_entry(q1, ent))
            
            # Editable Q2 entry
            q2_entry = ctk.CTkEntry(row_frame, width=80, placeholder_text="0.00")
            q2_entry.insert(0, str(entry['q2_grade']) if entry['q2_grade'] is not None else "")
            q2_entry.pack(side="left", padx=5)
            q2_entry.bind("<KeyRelease>", lambda e, ent=entry, q2=q2_entry: self.update_q2_from_entry(q2, ent))
            
            # Final label (auto-updated)
            final_label = ctk.CTkLabel(row_frame, text=str(entry['final_grade']) if entry['final_grade'] is not None else "", width=80)
            final_label.pack(side="left", padx=5)
            
            # Status dropdown
            status_var = ctk.StringVar(value=entry.get('action_taken', 'PASSED'))
            status_menu = ctk.CTkOptionMenu(row_frame, values=["PASSED", "FAILED", "INCOMPLETE"], variable=status_var, width=80)
            status_menu.pack(side="left", padx=5)
            status_var.trace("w", lambda *args, var=status_var, ent=entry: self.update_status_from_var(var, ent))
            
            # Remove button
            ctk.CTkButton(row_frame, text="Remove", width=60, command=lambda e=entry: self.remove_subject(grade_level, semester, e, list_frame)).pack(side="left", padx=5)
            
            # Store references for final update
            entry['_widgets'] = {
                'final_label': final_label,
                'q1_entry': q1_entry,
                'q2_entry': q2_entry
            }

    def update_subject_from_combo(self, combo, entry):
        """Update subject in entry when combobox changes."""
        subject_name = combo.get()
        entry['subject_name'] = subject_name
        entry['subject_id'] = next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == subject_name), None)

    def update_subject_from_combo_value(self, value, entry):
        """Update subject in entry when value is selected."""
        entry['subject_name'] = value
        entry['subject_id'] = next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == value), None)
        # also update type to match master when name changes
        new_type = next((s.get('subject_type') for s in self.available_subjects if s.get('subject_name') == value), None)
        if new_type is not None:
            entry['subject_type'] = new_type

    def update_q1_from_entry(self, q1_entry, entry):
        """Update Q1 grade in entry and recalculate final."""
        try:
            val = float(q1_entry.get()) if q1_entry.get() else None
            if val is not None and (val < 0 or val > 100):
                q1_entry.configure(border_color="red", border_width=2)
            else:
                q1_entry.configure(border_color="#979DA2", border_width=1)
            entry['q1_grade'] = val
            self.update_final_in_list(entry)
        except ValueError:
            q1_entry.configure(border_color="red", border_width=2)

    def update_q2_from_entry(self, q2_entry, entry):
        """Update Q2 grade in entry and recalculate final."""
        try:
            val = float(q2_entry.get()) if q2_entry.get() else None
            if val is not None and (val < 0 or val > 100):
                q2_entry.configure(border_color="red", border_width=2)
            else:
                q2_entry.configure(border_color="#979DA2", border_width=1)
            entry['q2_grade'] = val
            self.update_final_in_list(entry)
        except ValueError:
            q2_entry.configure(border_color="red", border_width=2)

    def update_status_from_var(self, status_var, entry):
        """Update status in entry."""
        entry['action_taken'] = status_var.get()

    def update_final_in_list(self, entry):
        """Recalculate and update final grade in the list."""
        try:
            q1 = entry['q1_grade']
            q2 = entry['q2_grade']
            if q1 is not None and q2 is not None:
                final = (q1 + q2) / 2
                entry['final_grade'] = final
                if '_widgets' in entry:
                    entry['_widgets']['final_label'].configure(text=f"{final:.2f}")
            else:
                entry['final_grade'] = None
                if '_widgets' in entry:
                    entry['_widgets']['final_label'].configure(text="")
        except:
            pass

    def remove_subject(self, grade_level, semester, entry, list_frame):
        """Remove a subject from a semester."""
        key = f"{grade_level}_{semester}"
        if entry in self.scholastic_data.get(key, []):
            self.scholastic_data[key].remove(entry)
            self.refresh_semester_list(grade_level, semester, list_frame)

    def create_remedial_section(self, parent, row):
        """Create remedial classes section."""
        frame = ctk.CTkFrame(parent)
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        header = ctk.CTkLabel(frame, text="Remedial Classes (Optional)", font=ctk.CTkFont(size=12, weight="bold"))
        header.grid(row=0, column=0, sticky="w", padx=10, pady=5)

        input_frame = ctk.CTkFrame(frame)
        input_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        input_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(input_frame, text="Subject:").grid(row=0, column=0, sticky="e", padx=5)
        remedial_subject_menu = ScrollableComboBox(input_frame, values=[s.get('subject_name', '') for s in self.available_subjects], width=200)
        remedial_subject_menu.grid(row=0, column=1, sticky="ew", padx=5)
        self.semester_list_refs["remedial_menu"] = remedial_subject_menu

        ctk.CTkLabel(input_frame, text="Conducted From:").grid(row=0, column=2, sticky="e", padx=5)
        conducted_from_entry = DateEntry(input_frame, width=12, background='darkblue', foreground='white', borderwidth=2, year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        conducted_from_entry.grid(row=0, column=3, padx=5)

        ctk.CTkLabel(input_frame, text="Conducted To:").grid(row=0, column=4, sticky="e", padx=5)
        conducted_to_entry = DateEntry(input_frame, width=12, background='darkblue', foreground='white', borderwidth=2, year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        conducted_to_entry.grid(row=0, column=5, padx=5)

        ctk.CTkLabel(input_frame, text="Sem Final:").grid(row=0, column=6, sticky="e", padx=5)
        rem_sem_entry = ctk.CTkEntry(input_frame, width=60)
        rem_sem_entry.grid(row=0, column=7, padx=5)

        ctk.CTkLabel(input_frame, text="Remedial Mark:").grid(row=0, column=8, sticky="e", padx=5)
        rem_mark_entry = ctk.CTkEntry(input_frame, width=60)
        rem_mark_entry.grid(row=0, column=9, padx=5)

        ctk.CTkLabel(input_frame, text="Recomputed:").grid(row=0, column=10, sticky="e", padx=5)
        rem_recomp_entry = ctk.CTkEntry(input_frame, width=60)
        rem_recomp_entry.grid(row=0, column=11, padx=5)

        rem_action_var = ctk.StringVar(value="PASSED")
        rem_action_menu = ctk.CTkOptionMenu(input_frame, variable=rem_action_var, values=["PASSED", "FAILED"])
        rem_action_menu.grid(row=0, column=12, padx=5)

        add_remedial_btn = ctk.CTkButton(
            input_frame, text="+", width=40,  fg_color="green", text_color="white",
            command=lambda: self.add_remedial(remedial_subject_menu, conducted_from_entry, conducted_to_entry, rem_sem_entry, rem_mark_entry, rem_recomp_entry, rem_action_var, list_frame)
        )
        add_remedial_btn.grid(row=0, column=13, padx=5)

        list_frame = ctk.CTkFrame(frame)
        list_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        list_frame.grid_columnconfigure(0, weight=1)
        self.semester_list_refs["remedial_list"] = list_frame

    def add_remedial(self, subject_var, conducted_from, conducted_to, sem_entry, mark_entry, recomp_entry, action_var, list_frame, grade_level=None, semester=None):
        """Add a remedial class entry. If grade_level and semester are provided, store them with the entry."""
        subject_name = subject_var.get().strip()
        if not subject_name:
            self.msg.configure(text="Select a subject.", text_color="red")
            return

        subject_id = next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == subject_name), None)
        if not subject_id:
            self.msg.configure(text="Subject not found.", text_color="red")
            return

        try:
            sem_final = float(sem_entry.get()) if sem_entry.get() else None
            rem_mark = float(mark_entry.get()) if mark_entry.get() else None
            recomp = float(recomp_entry.get()) if recomp_entry.get() else None
        except ValueError:
            self.msg.configure(text="Grades must be numeric.", text_color="red")
            return

        entry = {
            "subject_id": subject_id,
            "subject_name": subject_name,
            "conducted_from": str(conducted_from.get_date()),
            "conducted_to": str(conducted_to.get_date()),
            "sem_final_grade": sem_final,
            "remedial_class_mark": rem_mark,
            "recomputed_final_grade": recomp,
            "action_taken": action_var.get(),
            "grade_level": grade_level,
            "semester": semester
        }
        
        self.remedial_data.append(entry)
        self.msg.configure(text="Remedial record added.", text_color="green")
        sem_entry.delete(0, "end")
        mark_entry.delete(0, "end")
        recomp_entry.delete(0, "end")
        # Refresh remedial list; if grade/sem provided, show only matching entries
        try:
            if grade_level is not None and semester is not None:
                self.refresh_remedial_list(list_frame, grade_level, semester)
            else:
                self.refresh_remedial_list(list_frame)
        except Exception:
            self.refresh_remedial_list(list_frame)

    def refresh_remedial_list(self, list_frame, grade_level=None, semester=None):
        """Refresh remedial class list display. If grade_level and semester provided, show only matching entries."""
        for widget in list_frame.winfo_children():
            widget.destroy()

        for entry in self.remedial_data:
            if grade_level is not None and semester is not None:
                if entry.get('grade_level') != grade_level or entry.get('semester') != semester:
                    continue
            row = ctk.CTkFrame(list_frame)
            row.pack(fill="x", padx=5, pady=2)
            text = f"{entry['subject_name']} - From:{entry.get('conducted_from', 'N/A')} To:{entry.get('conducted_to', 'N/A')} Sem:{entry['sem_final_grade']} Rem:{entry['remedial_class_mark']} Recomp:{entry['recomputed_final_grade']}"
            ctk.CTkLabel(row, text=text).pack(side="left", padx=5)
            ctk.CTkButton(row, text="Remove", width=60, command=lambda e=entry, lf=list_frame: self.remove_remedial(e, lf)).pack(side="right", padx=5)

    def remove_remedial(self, entry, list_frame):
        """Remove a remedial record and refresh the corresponding list display."""
        if entry in self.remedial_data:
            grade_level = entry.get('grade_level')
            semester = entry.get('semester')
            self.remedial_data.remove(entry)
            try:
                if grade_level is not None and semester is not None:
                    self.refresh_remedial_list(list_frame, grade_level, semester)
                else:
                    self.refresh_remedial_list(list_frame)
            except Exception:
                self.refresh_remedial_list(list_frame)

    def _date_to_str(self, entry):
        """Return string value of a DateEntry unless it's still the default date.
        The default (current) date is considered unselected; returns None to
        allow insert/update queries to store NULL instead of an arbitrary
        date.
        """
        try:
            val = entry.get_date()
        except Exception:
            return None
        if val == getattr(self, 'default_date', None):
            return None
        return str(val)

    def _validate_dates(self):
        """Return list of calendar attributes still set to the initial default date.

        This helper may be used for diagnostics or future warnings. Currently
        the save logic does not block on default values; they will be converted
        to NULL by ``_date_to_str``.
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

    def save_student(self):
        from models.student import StudentModel
        from models.scholastic_record import ScholasticRecordModel
        from tkinter import messagebox
        
        student_model = StudentModel(self.controller.db_manager)
        scholastic_model = ScholasticRecordModel(self.controller.db_manager)
        
        # Validate required personal info fields
        # (calendar entries left at the default date will be stored as NULL)
        # previously we blocked saves when defaults remained; now let _date_to_str
        # return None so the database gets NULL. Remove early return.
        lrn = self.lrn_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        first_name = self.first_name_entry.get().strip()
        
        if not lrn:
            messagebox.showwarning("Incomplete Data", "LRN is required.")
            self.msg.configure(text="Error: LRN is required.", text_color="red")
            return
        if not last_name or not first_name:
            messagebox.showwarning("Incomplete Data", "Last name and first name are required.")
            self.msg.configure(text="Error: Last name and first name are required.", text_color="red")
            return
        
        # Validate eligibility selection
        eligibility_choice = self.eligibility_var.get()
        score_value = self.score_entry.get().strip()
        
        if eligibility_choice == "None":
            messagebox.showwarning("Incomplete Data", "Please select an eligibility method.")
            self.msg.configure(text="Error: Select an eligibility method.", text_color="red")
            return
        
        # if not score_value:
        #     score_label = self.score_label.cget("text").replace(":", "")
        #     messagebox.showwarning("Incomplete Data", f"{score_label} is required for the selected eligibility method.")
        #     self.msg.configure(text=f"Error: {score_label} is required.", text_color="red")
        #     return
        
        # Validate that all grades (11 and 12) have at least one grade per subject
        # Remedial records are optional per semester
        validation_errors = []
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                key = f"{grade_level}_{semester}"
                subjects = self.scholastic_data.get(key, [])
                
                if not subjects:
                    validation_errors.append(f"Grade {grade_level} - Semester {semester}: No subjects entered")
                else:
                    # Check if each subject has at least one grade
                    for subject in subjects:
                        q1 = subject.get('q1_grade')
                        q2 = subject.get('q2_grade')
                        final = subject.get('final_grade')
                        
                        # At least one grade must be provided
                        if q1 is None and q2 is None and final is None:
                            subj_name = subject.get('subject_name', 'Unknown')
                            validation_errors.append(f"Grade {grade_level} - Semester {semester} - {subj_name}: Please provide at least one grade (Q1, Q2, or Final)")
        
        if validation_errors:
            error_message = "Cannot save student. Please fix these issues:\n\n" + "\n".join(validation_errors)
            messagebox.showerror("Grade Validation Error", error_message)
            self.msg.configure(text="Error: Missing or incomplete grades", text_color="red")
            return
        
        
        # Convert eligibility choice to database fields
        hs_completer = ""
        jhs_completer = ""
        pept_passer = ""
        als_passer = ""
        hs_gen_ave = None
        jhs_gen_ave = None
        pept_rating = ""
        als_rating = ""
        
        if eligibility_choice == "High School Graduate":
            hs_completer = "/"
            hs_gen_ave = score_value
        elif eligibility_choice == "Junior High School Graduate":
            jhs_completer = "/"
            jhs_gen_ave = score_value
        elif eligibility_choice == "PEPT Passer":
            pept_passer = "/"
            pept_rating = score_value or ""
        elif eligibility_choice == "ALS Passer":
            als_passer = "/"
            als_rating = score_value or ""
        
        student_data = {
            "lrn": lrn,
            "last_name": last_name,
            "first_name": first_name,
            "middle_name": self.middle_name_entry.get().strip(),
            "birth_date": self._date_to_str(self.dob_entry),
            "sex": self.sex_var.get(),
            "shs_admission_date": self._date_to_str(self.shs_admission_date_entry),
            "hs_completer": hs_completer,
            "hs_gen_ave": hs_gen_ave,
            "jhs_completer": jhs_completer,
            "jhs_gen_ave": jhs_gen_ave,
            "grad_completion_date": self._date_to_str(self.grad_completion_date_entry),
            "prev_school_name": self.prev_school_name_entry.get().strip(),
            "prev_school_address": self.prev_school_address_entry.get().strip(),
            "pept_passer": pept_passer,
            "pept_rating": pept_rating,
            "als_passer": als_passer,
            "als_rating": als_rating,
            "others_specify": self.others_specify_entry.get().strip(),
            "exam_assessment_date": self._date_to_str(self.exam_assessment_date_entry),
            "clc_name_address": self.clc_name_address_entry.get().strip(),
            "strand_id": self.semester_meta.get("11_1", {}).get("strand_id"),  # Get strand from grade 11, semester 1
            "curriculum_year_id": self.curr_year_map.get(self.curr_year_var.get()) or None,
            "shs_gen_ave": None,
            "awards_honors": None,
            "shs_graduation_date": None,
        }
        # Calculate SHS General Average across Grade 11 and 12 final grades
        finals = []
        for key, subjects in self.scholastic_data.items():
            try:
                grade_level = int(key.split("_")[0])
            except Exception:
                continue
            if grade_level not in (11, 12):
                continue
            for subj in subjects:
                final = subj.get('final_grade')
                # If final not provided, try to compute from q1/q2 (or q3/q4 stored as q1/q2)
                if final is None:
                    q1 = subj.get('q1_grade')
                    q2 = subj.get('q2_grade')
                    if q1 is not None and q2 is not None:
                        try:
                            final = (float(q1) + float(q2)) / 2.0
                        except Exception:
                            final = None
                if final is not None:
                    try:
                        finals.append(float(final))
                    except Exception:
                        pass

        if finals:
            avg = sum(finals) / len(finals)
            shs_gen_ave = round(avg, 2)
            # Determine awards (store exact text as requested)
            awards = ""
            if shs_gen_ave >= 98:
                awards = "WITH HIGHEST HONORS"
            elif shs_gen_ave >= 95:
                awards = "WITH HIGH HONORS"
            elif shs_gen_ave >= 90 and shs_gen_ave < 95:
                awards = "WITH HONORS"
            print(f"DEBUG: Calculated SHS Gen Ave={shs_gen_ave}, Awards='{awards}'")
            student_data['shs_gen_ave'] = shs_gen_ave
            student_data['awards_honors'] = awards if awards else None

        try:
            student_model.add_student(student_data)
            lrn_value = student_data["lrn"]
            curr_year_id = self.curr_year_map.get(self.curr_year_var.get())
            
            # Save scholastic records
            for key, subjects in self.scholastic_data.items():
                grade_level, semester = map(int, key.split("_"))
                meta = self.semester_meta.get(key, {})
                for subject_entry in subjects:
                    # if user provided/changed a subject type, update master
                    s_type = subject_entry.get('subject_type')
                    if s_type:
                        try:
                            # find id either directly or from name
                            sid = subject_entry.get('subject_id') or next((s.get('subject_id') for s in self.available_subjects if s.get('subject_name') == subject_entry.get('subject_name')), None)
                            if sid:
                                self.controller.db_manager.execute_query(
                                    "UPDATE subject_masters SET subject_type = %s WHERE subject_id = %s",
                                    (s_type, sid)
                                )
                        except Exception as e:
                            print(f"Failed updating master type for subject during save: {e}")
                    scholastic_model.add_subject_grade(lrn_value, grade_level, semester, subject_entry, curr_year_id, meta)
            
            # Save remedial records with their corresponding grade_level and semester
            for rem_entry in self.remedial_data:
                grade_level = rem_entry.get('grade_level')
                semester = rem_entry.get('semester')
                scholastic_model.add_remedial_record(lrn_value, rem_entry, grade_level=grade_level, semester=semester, school_year=None)
            
            self.msg.configure(text="Student and scholastic records saved successfully!", text_color="green")
            
            # Check if default strand is used
            default_strand_id = None
            if self.strands:
                default_strand_id = self.strands[0].get('strand_id')
            is_default_strand = student_data.get('strand_id') == default_strand_id
            
            if is_default_strand:
                messagebox.showinfo("Record Saved", "Student record saved successfully!\n\nNote: The default strand was used. Please update to the correct strand if necessary.")
            else:
                messagebox.showinfo("Record Saved", "Student record saved successfully!")
            
            self.clear_fields()
        except Exception as e:
            print(f"Error saving student: {e}")
            import traceback
            traceback.print_exc()
            self.msg.configure(text=f"Error: {str(e)}", text_color="red")

    def clear_fields(self):
        self.lrn_entry.delete(0, "end")
        self.last_name_entry.delete(0, "end")
        self.first_name_entry.delete(0, "end")
        self.middle_name_entry.delete(0, "end")
        self.dob_entry.set_date(datetime.now().date())
        self.shs_admission_date_entry.set_date(datetime.now().date())
        self.score_entry.delete(0, "end")
        self.eligibility_var.set("None")
        self.score_label.configure(text="General Average:")
        self.grad_completion_date_entry.set_date(datetime.now().date())
        self.prev_school_name_entry.delete(0, "end")
        self.prev_school_address_entry.delete(0, "end")
        self.others_specify_entry.delete(0, "end")
        self.exam_assessment_date_entry.set_date(datetime.now().date())
        self.clc_name_address_entry.delete(0, "end")
        try:
            self.curr_year_var.set("")
        except Exception:
            pass
        
        # Clear semester metadata fields
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                for field in ["school_year", "section", "school_name", "school_id", "adviser", "authorized_person"]:
                    key = f"{grade_level}_{semester}_{field}"
                    if key in self.semester_list_refs:
                        try:
                            self.semester_list_refs[key].delete(0, "end")
                        except Exception:
                            pass
        
        self.scholastic_data = {f"{g}_{s}": [] for g in [11, 12] for s in [1, 2]}
        # Set default strand_id to the first strand if available
        default_strand_id = None
        if self.strands:
            default_strand_id = self.strands[0].get('strand_id')
        self.semester_meta = {f"{g}_{s}": {"strand_id": default_strand_id, "grade_level": g, "school_name": "", "school_id": "", "school_year": "", "section": "", "adviser": "", "authorized_person": ""} for g in [11, 12] for s in [1, 2]}
        self.remedial_data = []
        # Refresh UI lists for semesters to clear displayed subjects
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                list_key = f"{grade_level}_{semester}_list"
                list_frame = self.semester_list_refs.get(list_key)
                try:
                    if list_frame:
                        self.refresh_semester_list(grade_level, semester, list_frame)
                except Exception:
                    pass

        # Refresh remedial lists for each semester
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                rkey = f"{grade_level}_{semester}_remedial_list"
                rframe = self.semester_list_refs.get(rkey)
                try:
                    if rframe:
                        self.refresh_remedial_list(rframe, grade_level, semester)
                except Exception:
                    pass
        # Also handle old single remedial_list key if exists
        try:
            if 'remedial_list' in self.semester_list_refs:
                self.refresh_remedial_list(self.semester_list_refs['remedial_list'])
        except Exception:
            pass

        # Reset strand comboboxes and subject menus to defaults
        for grade_level in [11, 12]:
            for semester in [1, 2]:
                strand_key = f"{grade_level}_{semester}_strand"
                menu_key = f"{grade_level}_{semester}_menu"
                try:
                    strand = self.semester_list_refs.get(strand_key)
                    if strand and isinstance(strand, ctk.CTkComboBox):
                        values = strand.cget('values') if hasattr(strand, 'cget') else None
                        if values:
                            try:
                                strand.set(values[0])
                            except Exception:
                                pass
                except Exception:
                    pass
                try:
                    menu = self.semester_list_refs.get(menu_key)
                    if menu and isinstance(menu, ctk.CTkComboBox):
                        try:
                            menu.set("")
                        except Exception:
                            pass
                except Exception:
                    pass
