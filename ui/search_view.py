import customtkinter as ctk
import threading
import time

class SearchView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.parent = parent
        self.is_searching = False
        self.rendered_rows = {}  # Cache for rendered rows

        # self.search_students()
        self.label = ctk.CTkLabel(self, text="Search Students", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.pack(pady=10)

        self.search_frame = ctk.CTkFrame(self)
        self.search_frame.pack(fill="x", padx=20, pady=10)

        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Enter LRN or Name...", width=400)
        self.search_entry.pack(side="left", padx=10, pady=10)

        self.search_btn = ctk.CTkButton(self.search_frame, text="Search", command=self.search_students)
        self.search_btn.pack(side="left", padx=10, pady=10)
        self.refresh_btn = ctk.CTkButton(self.search_frame, text="Refresh", command=self.search_students)
        self.refresh_btn.pack(side="left", padx=10, pady=10)

        # Results Table (Placeholder using a scrollable frame)
        self.results_frame = ctk.CTkScrollableFrame(self, label_text="Search Results")
        self.results_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Loading indicator frame
        self.loading_frame = None

    def show_loading(self):
        """Display loading indicator"""
        if self.loading_frame:
            self.loading_frame.destroy()
        
        self.loading_frame = ctk.CTkFrame(self.results_frame)
        self.loading_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        spinner_frame = ctk.CTkFrame(self.loading_frame, fg_color="transparent")
        spinner_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(spinner_frame, text="⏳ Loading students...", font=ctk.CTkFont(size=14), text_color="gray").pack(pady=20)
        
        progress_bar = ctk.CTkProgressBar(spinner_frame, width=300, indeterminate_speed=2)
        progress_bar.pack(pady=10)
        progress_bar.start()

    def hide_loading(self):
        """Hide loading indicator"""
        if self.loading_frame:
            self.loading_frame.destroy()
            self.loading_frame = None

    def search_students(self):
        """Search students with loading indicator and threaded rendering"""
        if self.is_searching:
            return
        
        self.is_searching = True
        self.search_btn.configure(state="disabled")
        self.refresh_btn.configure(state="disabled")
        
        # Show loading indicator
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.loading_frame = None
        self.show_loading()
        self.update()
        
        # Start search in background thread
        search_thread = threading.Thread(target=self._search_and_render, daemon=True)
        search_thread.start()

    def _search_and_render(self):
        """Background thread for searching and rendering students efficiently"""
        try:
            from models.student import StudentModel
            student_model = StudentModel(self.controller.db_manager)
            
            # Fetch students
            results = student_model.search_students(self.search_entry.get())
            
            if not results:
                self.after(0, self._show_no_results)
                return
            
            # Get scholastic record counts in batch (optimized query)
            lrn_list = [s.get('lrn') for s in results]
            scholastic_counts = self._get_batch_scholastic_counts(lrn_list)
            
            # Hide loading and clear results
            self.after(0, self.hide_loading)
            self.after(0, lambda: self._clear_results_frame())
            self.update()
            
            # Render students progressively
            for idx, student in enumerate(results):
                self.after(0, self._render_student_row, student, scholastic_counts)
                # Add small delay to prevent UI freezing
                time.sleep(0.01)
            
            self.after(0, self._finalize_search)
            
        except Exception as e:
            print(f"Error during search: {e}")
            self.after(0, lambda: self._show_error(str(e)))
        finally:
            self.is_searching = False
            self.after(0, lambda: self.search_btn.configure(state="normal"))
            self.after(0, lambda: self.refresh_btn.configure(state="normal"))

    def _get_batch_scholastic_counts(self, lrn_list):
        """Fetch all scholastic record counts in a single query for performance"""
        if not lrn_list:
            return {}
        
        try:
            placeholders = ','.join(['%s'] * len(lrn_list))
            query = f"""
                SELECT student_lrn, COUNT(*) as cnt 
                FROM scholastic_records 
                WHERE student_lrn IN ({placeholders})
                GROUP BY student_lrn
            """
            rows = self.controller.db_manager.execute_query(query, lrn_list)
            
            # Convert to dict for O(1) lookup
            counts = {}
            if rows:
                for row in rows:
                    counts[row.get('student_lrn')] = row.get('cnt', 0)
            return counts
        except Exception as e:
            print(f"Error fetching scholastic counts: {e}")
            return {}

    def _clear_results_frame(self):
        """Clear all widgets from results frame"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.rendered_rows.clear()

    def _render_student_row(self, student, scholastic_counts):
        """Render a single student row"""
        try:
            lrn = student.get('lrn', '')
            
            # Skip if already rendered
            if lrn in self.rendered_rows:
                return
            
            row = ctk.CTkFrame(self.results_frame)
            row.pack(fill="x", padx=5, pady=6)
            self.rendered_rows[lrn] = row

            name = f"{student.get('last_name','')}, {student.get('first_name','')}"
            title = ctk.CTkLabel(row, text=f"{lrn} - {name}", font=ctk.CTkFont(size=14, weight="bold"))
            title.pack(anchor="w", padx=10)

            # Encoded data summary (optimized string building)
            birth = student.get('birth_date', '') or ''
            shs = student.get('shs_admission_date', '') or ''
            prev_school = student.get('prev_school_name', '') or ''

            # Determine eligibility (optimized)
            elig = "None"
            elig_score = ''
            if student.get('hs_completer'):
                elig = 'HS Graduate'
                elig_score = student.get('hs_gen_ave') or ''
            elif student.get('jhs_completer'):
                elig = 'JHS Graduate'
                elig_score = student.get('jhs_gen_ave') or ''
            elif student.get('pept_passer'):
                elig = 'PEPT Passer'
                elig_score = student.get('pept_rating') or ''
            elif student.get('als_passer'):
                elig = 'ALS Passer'
                elig_score = student.get('als_rating') or ''

            # Get scholastic count from batch query (no additional DB call)
            schol_cnt = scholastic_counts.get(lrn, 0)

            elig_text = f"({elig_score})" if elig_score else ""
            details = f"Birth: {birth}  |  SHS Adm: {shs}  |  Eligibility: {elig} {elig_text}  |  Prev School: {prev_school}  |  Scholastic Records: {schol_cnt}"
            ctk.CTkLabel(row, text=details, wraplength=900, justify="left").pack(anchor="w", padx=12, pady=(2,6))

            btn_frame = ctk.CTkFrame(row)
            btn_frame.pack(anchor="e", padx=10)
            ctk.CTkButton(btn_frame, text="Export SF10",fg_color="#1e40af", width=120, command=lambda s=student: self.export_student(s)).pack(side="right", padx=5)
            ctk.CTkButton(btn_frame, text="Edit", width=80, command=lambda s=student: self.edit_student(s)).pack(side="right", padx=5)
        except Exception as e:
            print(f"Error rendering row: {e}")

    def _show_no_results(self):
        """Show message when no results found"""
        self.hide_loading()
        empty_frame = ctk.CTkFrame(self.results_frame)
        empty_frame.pack(fill="both", expand=True, padx=5, pady=20)
        ctk.CTkLabel(empty_frame, text="No students found", font=ctk.CTkFont(size=14), text_color="gray").pack(pady=20)

    def _show_error(self, error_msg):
        """Show error message"""
        self.hide_loading()
        error_frame = ctk.CTkFrame(self.results_frame)
        error_frame.pack(fill="both", expand=True, padx=5, pady=20)
        ctk.CTkLabel(error_frame, text=f"Error: {error_msg}", font=ctk.CTkFont(size=12), text_color="red").pack(pady=20)

    def _finalize_search(self):
        """Finalize search completion"""
        if not self.rendered_rows:
            self._show_no_results()

    def edit_student(self, student):
        student_lrn = student['lrn']
        from ui.editStudentInfo import EditStudentInfo
        edit_window = ctk.CTkToplevel(self)
        edit_window.title(f"Edit Student - {student['lrn']}")
        edit_window.geometry("400x400")
        EditStudentInfo(edit_window, self.controller,student_lrn).pack(fill="both", expand=True)
        #withdraw the dashboard so it doesn't interfere with the edit window
        edit_window.attributes("-fullscreen",True)
        self.controller.withdraw()

    def export_student(self, student):
        from utils.exporter import ExcelExporter
        import os
        import threading
        import subprocess
        
        print("\n=== EXPORT INITIATED ===")
        print(f"Full student dict: {student}")
        print(f"grad_completion_date in student: {'grad_completion_date' in student}")
        print(f"grad_completion_date value: {student.get('grad_completion_date')}")
        print("=== END INITIAL PRINT ===\n")
        
        template = os.path.join("assets", "template.xlsx")
        output = f"SF10_{student['last_name']}_{student['first_name']}_{student['middle_name']}_{student['lrn']}.xlsx"
        
        # Create progress dialog
        progress_dialog = ctk.CTkToplevel(self)
        progress_dialog.title("Exporting SF10")
        progress_dialog.geometry("400x150")
        progress_dialog.resizable(False, False)
        
        # Make it modal
        progress_dialog.attributes('-topmost', True)
        progress_dialog.grab_set()
        
        frame = ctk.CTkFrame(progress_dialog)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        label = ctk.CTkLabel(frame, text="Exporting student SF10 form...", font=ctk.CTkFont(size=12))
        label.pack(pady=10)
        
        progress_bar = ctk.CTkProgressBar(frame, width=350)
        progress_bar.pack(pady=10)
        progress_bar.set(0)
        
        status_label = ctk.CTkLabel(frame, text="Preparing...", font=ctk.CTkFont(size=10), text_color="gray")
        status_label.pack(pady=5)
        
        def export_in_thread():
            try:
                # Update progress
                progress_bar.set(0.25)
                status_label.configure(text="Loading template...")
                self.update()
                
                exporter = ExcelExporter(template, db_manager=self.controller.db_manager)
                
                # Update progress
                progress_bar.set(0.5)
                status_label.configure(text="Processing data...")
                self.update()
                
                # Pass student LRN to fetch scholastic records from database
                exporter.export_student_sf10(student, output, lrn=student['lrn'])
                
                # Update progress
                progress_bar.set(0.95)
                status_label.configure(text="Finalizing...")
                self.update()
                
                print(f"Exported to {output}")
                
                # Complete progress
                progress_bar.set(1.0)
                status_label.configure(text="Export complete! Opening file...")
                self.update()
                
                # Wait a moment then close dialog and open file
                import time
                time.sleep(0.5)
                
                # Open the exported file
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(output)
                    else:  # macOS/Linux
                        subprocess.Popen(['open', output])
                except Exception as e:
                    print(f"Could not open file: {e}")
                    from tkinter import messagebox
                    messagebox.showinfo("Export Complete", f"Student SF10 exported successfully to:\n{output}")
                
                progress_dialog.destroy()
                
            except Exception as e:
                status_label.configure(text=f"Error: {str(e)}", text_color="red")
                from tkinter import messagebox
                messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
                progress_dialog.destroy()
        
        # Run export in background thread
        export_thread = threading.Thread(target=export_in_thread)
        export_thread.daemon = True
        export_thread.start()
