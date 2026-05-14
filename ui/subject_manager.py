import customtkinter as ctk
from datetime import datetime
import threading
import time


class SubjectManager(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.subject_row_frames = {}
        self.msg_after_id = None
        self.is_rendering = False  # Flag to prevent duplicate renders
        self.loading_frame = None  # Loading indicator frame
        
        # Performance caches
        self.curriculum_years = []  # list of dicts {curriculum_year_id, year}
        self.strands = []  # list of dicts {strand_id, strand_name}
        self._all_subjects_cache = []  # cache of all subjects from last query
        self._search_filter_timer = None  # debounce timer for search
        self._open_dropdowns = []  # Track open dropdown menus for cleanup
        self._rendered_subjects = set()  # Track rendered subject IDs to avoid duplicates

        title = ctk.CTkLabel(self, text="Subject Manager", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, columnspan=2, pady=10)

        # Form
        ctk.CTkLabel(self, text="Subject Code:").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self.code_label = ctk.CTkLabel(self, text="(Auto-generated)", text_color="gray")
        self.code_label.grid(row=1, column=1, sticky="w", padx=10, pady=5)

        ctk.CTkLabel(self, text="Subject Name:").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.name_entry = ctk.CTkEntry(self, width=300)
        self.name_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5)

        ctk.CTkLabel(self, text="Subject Type:").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self.type_var = ctk.StringVar(value="CORE")
        self.type_menu = ctk.CTkOptionMenu(self, values=["CORE", "APPLIED", "SPECIALIZED", "OTHER_SUBJECTS"], variable=self.type_var)
        self.type_menu.grid(row=3, column=1, sticky="w", padx=10, pady=5)

        ctk.CTkLabel(self, text="Description:").grid(row=4, column=0, sticky="ne", padx=10, pady=5)
        self.desc_entry = ctk.CTkEntry(self, width=300)
        self.desc_entry.grid(row=4, column=1, sticky="w", padx=10, pady=5)

        self.save_btn = ctk.CTkButton(self, text="Add Subject", command=self.add_subject)
        self.save_btn.grid(row=5, column=0, columnspan=2, pady=15)

        self.msg = ctk.CTkLabel(self, text="", text_color="green")
        self.msg.grid(row=6, column=0, columnspan=2)

        # List of existing subjects - full width
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=7, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(7, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.subjects_list = ctk.CTkScrollableFrame(self.list_frame, label_text="Stored Subjects")
        # Search bar for filtering subjects
        self.search_var = ctk.StringVar(value="")
        self.year_var = ctk.StringVar(value="All Years")
        search_bar = ctk.CTkFrame(self.list_frame)
        search_bar.pack(fill="x", padx=6, pady=(6,0))
        ctk.CTkLabel(search_bar, text="Search:").pack(side="left", padx=(6,4))
        self.search_entry = ctk.CTkEntry(search_bar, textvariable=self.search_var, width=250)
        self.search_entry.pack(side="left", padx=(0,6))
        def _on_search_key(event=None):
            # Debounce search: cancel previous timer and set new one
            if self._search_filter_timer:
                self.after_cancel(self._search_filter_timer)
            self._search_filter_timer = self.after(300, self._apply_filter)
        self.search_entry.bind("<KeyRelease>", _on_search_key)
        
        ctk.CTkLabel(search_bar, text="Year:").pack(side="left", padx=(10,4))
        self.year_menu = ctk.CTkOptionMenu(search_bar, values=["All Years"], variable=self.year_var, command=lambda v: self._apply_filter(), width=120)
        self.year_menu.pack(side="left", padx=(0,6))
        
        ctk.CTkButton(search_bar, text="Clear All", width=80, command=lambda: (self.search_var.set(""), self.year_var.set("All Years"), self._apply_filter())).pack(side="left", padx=6)

        self.subjects_list.pack(fill="both", expand=True, padx=0, pady=6)

        # Bind mouse wheel to prevent scroll propagation
        self._bind_mousewheel_to_scrollable_frame()
        
        # Bind visibility changes to cleanup dropdowns
        self.bind('<Visibility>', self._on_visibility_change)

        # Show initial message instead of loading immediately
        self._show_initial_message()

    def _show_initial_message(self):
        """Show initial message prompting user to search or load subjects."""
        try:
            initial_frame = ctk.CTkFrame(self.subjects_list)
            initial_frame.pack(fill="both", expand=True, padx=5, pady=20)
            
            ctk.CTkLabel(initial_frame, text="🔍 Search subjects or select a year to load", 
                        font=ctk.CTkFont(size=14), text_color="gray").pack(pady=10)
            
            load_all_btn = ctk.CTkButton(initial_frame, text="Load All Subjects", 
                                       command=self._load_all_subjects)
            load_all_btn.pack(pady=10)
        except Exception as e:
            print(f"Error showing initial message: {e}")

    def _load_all_subjects(self):
        """Load all subjects when user clicks the button."""
        # Clear initial message
        for widget in self.subjects_list.winfo_children():
            widget.destroy()
        self.refresh_async()

    def _bind_mousewheel_to_scrollable_frame(self):
        """Prevent mouse wheel scroll from propagating to parent when hovering over scrollable area."""
        try:
            # Bind mouse wheel events to the scrollable frame's canvas
            if hasattr(self.subjects_list, '_canvas'):
                canvas = self.subjects_list._canvas
                def _on_mousewheel(event):
                    # Consume the event to prevent propagation
                    return "break"
                canvas.bind("<MouseWheel>", _on_mousewheel)
                canvas.bind("<Button-4>", _on_mousewheel)
                canvas.bind("<Button-5>", _on_mousewheel)
        except Exception as e:
            print(f"Error binding mousewheel: {e}")

    def _on_visibility_change(self, event=None):
        """Handle visibility changes - close dropdowns when page is hidden."""
        try:
            # When page loses focus (visibility changes), close any open dropdowns
            if event and event.state == 'Hidden':
                self._close_all_dropdowns()
        except Exception:
            pass

    def _close_all_dropdowns(self):
        """Close all open dropdown menus."""
        try:
            # Close tracked dropdowns
            for dropdown in self._open_dropdowns:
                try:
                    if hasattr(dropdown, '_canvas') and dropdown._canvas.winfo_exists():
                        dropdown._canvas.delete('all')
                    if hasattr(dropdown, '_dropdown_menu') and dropdown._dropdown_menu.winfo_exists():
                        dropdown._dropdown_menu.destroy()
                except Exception:
                    pass
            self._open_dropdowns = []
            
            # Also hide any operations frames (inline edit/assign) which may have dropdowns
            for subject_id, row_info in list(self.subject_row_frames.items()):
                try:
                    ops_frame = row_info.get('operations')
                    if ops_frame and ops_frame.winfo_exists():
                        for w in ops_frame.winfo_children():
                            w.destroy()
                        ops_frame.pack_forget()
                except Exception:
                    pass
        except Exception as e:
            print(f"Error closing dropdowns: {e}")

    def _show_loading(self):
        """Display loading indicator in subjects list."""
        try:
            if self.loading_frame:
                self.loading_frame.destroy()
            
            self.loading_frame = ctk.CTkFrame(self.subjects_list)
            self.loading_frame.pack(fill="both", expand=True, padx=5, pady=5)
            
            spinner_frame = ctk.CTkFrame(self.loading_frame, fg_color="transparent")
            spinner_frame.pack(fill="both", expand=True)
            
            ctk.CTkLabel(spinner_frame, text="⏳ Loading subjects...", font=ctk.CTkFont(size=14), text_color="gray").pack(pady=20)
            
            progress_bar = ctk.CTkProgressBar(spinner_frame, width=300, indeterminate_speed=2)
            progress_bar.pack(pady=10)
            progress_bar.start()
        except Exception as e:
            print(f"Error showing loading: {e}")
    
    def _hide_loading(self):
        """Hide loading indicator."""
        try:
            if self.loading_frame:
                self.loading_frame.destroy()
                self.loading_frame = None
        except Exception as e:
            print(f"Error hiding loading: {e}")

    def _set_msg(self, text, color='green', timeout=2500):
        """Show a temporary message in the message label. Cancels any previous timer."""
        try:
            if self.msg_after_id:
                self.after_cancel(self.msg_after_id)
                self.msg_after_id = None
        except Exception:
            pass
        try:
            self.msg.configure(text=text, text_color=color)
        except Exception:
            return
        if timeout:
            self.msg_after_id = self.after(timeout, lambda: self.msg.configure(text=""))

    def _get_next_subject_code(self):
        """Generate next subject code by finding highest existing code number."""
        try:
            rows = self.controller.db_manager.execute_query(
                "SELECT subject_code FROM subject_masters ORDER BY subject_code DESC LIMIT 1"
            )
            if rows:
                last_code = rows[0].get('subject_code', 'SUB000')
                # Extract number from format like "SUB001"
                try:
                    num = int(last_code.replace('SUB', '').replace('sub', ''))
                    next_num = num + 1
                except:
                    next_num = 1
            else:
                next_num = 1
            return f"SUB{next_num:03d}"
        except Exception as e:
            print(f"Error generating subject code: {e}")
            return "SUB001"

    def _subject_name_exists(self, name):
        """Check if subject name already exists in database."""
        try:
            rows = self.controller.db_manager.execute_query(
                "SELECT subject_id FROM subject_masters WHERE LOWER(subject_name) = LOWER(%s)",
                (name,)
            )
            return len(rows) > 0
        except Exception:
            return False

    def add_subject(self):
        # Auto-generate code
        code = self._get_next_subject_code()
        name = self.name_entry.get().strip()
        s_type = self.type_var.get()
        desc = self.desc_entry.get().strip()

        if not name:
            self._set_msg("Subject Name is required.", "red")
            return
        
        # Check for duplicates
        if self._subject_name_exists(name):
            self._set_msg(f"Subject '{name}' already exists.", "red")
            return

        query = "INSERT INTO subject_masters (subject_code, subject_name, subject_type, description, created_at) VALUES (%s, %s, %s, %s, %s)"
        params = (code, name, s_type, desc, datetime.now())
        try:
            res = self.controller.db_manager.execute_query(query, params)
            self._set_msg(f"Subject '{code}' added.", "green")
            self.name_entry.delete(0, "end")
            self.desc_entry.delete(0, "end")
            # Clear cache and refresh
            self._all_subjects_cache = []
            self.refresh_async()
        except Exception as e:
            print(f"Error adding subject: {e}")
            self._set_msg("Failed to add subject.", "red")

    def load_auxiliary(self):
        """Load curriculum years and strands into cache. Only call if cache is empty."""
        if self.curriculum_years and self.strands:
            return  # Already cached, skip
        try:
            yrs = self.controller.db_manager.execute_query("SELECT curriculum_year_id, year FROM curriculum_years ORDER BY curriculum_year_id DESC") or []
            self.curriculum_years = yrs
        except Exception:
            self.curriculum_years = []
        try:
            s = self.controller.db_manager.execute_query("SELECT strand_id, strand_name FROM strands ORDER BY strand_name") or []
            self.strands = s
        except Exception:
            self.strands = []

    def open_edit(self, subject_id):
        # Inline edit in operations frame
        try:
            rows = self.controller.db_manager.execute_query(
                "SELECT subject_id, subject_code, subject_name, subject_type, description FROM subject_masters WHERE subject_id = %s",
                (subject_id,)
            )
            if not rows:
                return
            r = rows[0]
            # find operations frame
            row_info = self.subject_row_frames.get(subject_id)
            if not row_info:
                return

            operations_frame = row_info['operations']
            # clear operations frame and build inline edit widgets
            for w in operations_frame.winfo_children():
                w.destroy()
            
            # Make sure operations frame is visible
            operations_frame.pack(fill="x", padx=20, pady=0)

            # Show code as label (not editable)
            ctk.CTkLabel(operations_frame, text=f"Code: {r.get('subject_code')}", text_color="gray").pack(side='left', padx=6, pady=6)

            name_e = ctk.CTkEntry(operations_frame, width=280)
            name_e.insert(0, r.get('subject_name') or '')
            name_e.pack(side='left', padx=6, pady=6)

            type_var = ctk.StringVar(value=r.get('subject_type') or 'CORE')
            type_menu = ctk.CTkOptionMenu(operations_frame, values=['CORE', 'APPLIED', 'SPECIALIZED', 'OTHER_SUBJECTS'], variable=type_var, width=120)
            type_menu.pack(side='left', padx=6, pady=6)
            # Track this dropdown
            self._open_dropdowns.append(type_menu)

            def save_inline():
                new_name = name_e.get().strip()
                new_type = type_var.get()
                if not new_name:
                    self._set_msg('Subject Name required.', 'red')
                    return
                # Check if new name already exists (but allow same name for this subject)
                if new_name != r.get('subject_name') and self._subject_name_exists(new_name):
                    self._set_msg(f"Subject '{new_name}' already exists.", 'red')
                    return
                try:
                    self.controller.db_manager.execute_query(
                        'UPDATE subject_masters SET subject_name=%s, subject_type=%s WHERE subject_id=%s',
                        (new_name, new_type, subject_id)
                    )
                    self._set_msg('Subject updated.', 'green')
                    self._all_subjects_cache = []  # Clear cache
                    self.refresh_async()
                except Exception as e:
                    print(f'Failed to update subject: {e}')
                    self._set_msg('Failed to update subject.', 'red')

            def cancel_inline():
                for w in operations_frame.winfo_children():
                    w.destroy()
                operations_frame.pack_forget()  # Hide the operations frame when cancelled
                # Remove from open dropdowns tracking
                self._open_dropdowns = [d for d in self._open_dropdowns if d.winfo_exists()]

            ctk.CTkButton(operations_frame, text='Save',fg_color="green",text_color="white", command=save_inline, width=80).pack(side='right', padx=6)
            ctk.CTkButton(operations_frame, text='Cancel',fg_color="red",text_color="white", command=cancel_inline, width=80).pack(side='right', padx=6)
        except Exception as e:
            print(f'Error opening inline edit: {e}')

    def open_assign(self, subject_id):
        # Inline assign in operations frame
        try:
            # Load auxiliary data only if not already cached
            self.load_auxiliary()
            row_info = self.subject_row_frames.get(subject_id)
            if not row_info:
                return
            
            operations_frame = row_info['operations']
            # Clear operations frame and create inline assignment UI
            for w in operations_frame.winfo_children():
                w.destroy()
            
            # Make sure operations frame is visible
            operations_frame.pack(fill="x", padx=20, pady=0)
            
            ctk.CTkLabel(operations_frame, text="Curriculum Year:").pack(side='left', padx=6, pady=6)
            years = [y.get('year') for y in self.curriculum_years]
            year_var = ctk.StringVar(value=years[0] if years else '')
            year_menu = ctk.CTkOptionMenu(operations_frame, values=years, variable=year_var, width=140)
            year_menu.pack(side='left', padx=6, pady=6)
            # Track this dropdown
            self._open_dropdowns.append(year_menu)
            
            def save_assign_inline():
                sel_year = year_var.get()
                try:
                    cy = next((y for y in self.curriculum_years if y.get('year') == sel_year), None)
                    if not cy:
                        self._set_msg('Select curriculum year.', 'red')
                        return
                    try:
                        self.controller.db_manager.execute_query(
                            'INSERT INTO curriculum_subjects (curriculum_year_id, subject_id, created_at) VALUES (%s, %s, NOW())',
                            (cy.get('curriculum_year_id'), subject_id)
                        )
                        self._set_msg('Subject assigned to curriculum.', 'green')
                        self._all_subjects_cache = []  # Clear cache
                        self.refresh_async()
                    except Exception as e:
                        print(f'Error assigning subject: {e}')
                        self._set_msg('Failed to assign subject (maybe already exists).', 'red')
                except Exception as e:
                    print(f'Assign save error: {e}')
            
            def cancel_assign_inline():
                for w in operations_frame.winfo_children():
                    w.destroy()
                operations_frame.pack_forget()  # Hide the operations frame when cancelled
            
            ctk.CTkButton(operations_frame, text='Save',fg_color="green",text_color="white", command=save_assign_inline, width=80).pack(side='right', padx=6)
            ctk.CTkButton(operations_frame, text='Cancel',fg_color="red",text_color="white", command=cancel_assign_inline, width=80).pack(side='right', padx=6)
        except Exception as e:
            print(f'Error opening inline assign: {e}')

    def refresh(self):
        """Synchronous refresh (used for initial load)."""
        try:
            self.controller.db_manager.ensure_curriculum_years()
        except Exception:
            pass

        try:
            if not self.curriculum_years:
                years_data = self.controller.db_manager.execute_query("SELECT curriculum_year_id, year FROM curriculum_years ORDER BY year DESC") or []
                self.curriculum_years = years_data
            else:
                years_data = self.curriculum_years
            year_options = ["All Years"] + [str(y.get('year')) for y in years_data]
            self.year_menu.configure(values=year_options)
        except Exception as e:
            print(f"Error loading curriculum years: {e}")
            self.curriculum_years = []

        for widget in self.subjects_list.winfo_children():
            widget.destroy()
        self.subject_row_frames = {}
        self._rendered_subjects.clear()
        self._render_subjects()
    
    def refresh_async(self):
        """Asynchronous refresh with loading indicator and threading."""
        if self.is_rendering:
            return
        
        self.is_rendering = True
        
        # Show loading indicator
        for widget in self.subjects_list.winfo_children():
            widget.destroy()
        self.subject_row_frames = {}
        self._rendered_subjects.clear()
        self._show_loading()
        self.update()
        
        # Start background render thread
        render_thread = threading.Thread(target=self._background_render, daemon=True)
        render_thread.start()
    
    def _background_render(self):
        """Background thread for rendering subjects."""
        try:
            # Ensure curriculum years loaded
            try:
                self.controller.db_manager.ensure_curriculum_years()
            except Exception:
                pass
            
            # Load curriculum years if needed
            if not self.curriculum_years:
                years_data = self.controller.db_manager.execute_query("SELECT curriculum_year_id, year FROM curriculum_years ORDER BY year DESC") or []
                self.curriculum_years = years_data
                
                # Update year menu on main thread
                year_options = ["All Years"] + [str(y.get('year')) for y in self.curriculum_years]
                self.after(0, lambda: self.year_menu.configure(values=year_options))
            
            # Hide loading and clear
            self.after(0, self._hide_loading)
            self.after(0, lambda: self._clear_subjects_list())
            self.update()
            
            # Render subjects progressively
            self._render_subjects_progressive()
            
        except Exception as e:
            print(f"Error in background render: {e}")
        finally:
            self.is_rendering = False
    
    def _clear_subjects_list(self):
        """Clear subjects list on main thread."""
        for widget in self.subjects_list.winfo_children():
            widget.destroy()
        self.subject_row_frames = {}
        self._rendered_subjects.clear()

    def _apply_filter(self):
        """Apply search/year filter without full refresh. More efficient (async)."""
        if self.is_rendering:
            return
        
        # Clear initial message if present
        for widget in self.subjects_list.winfo_children():
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkLabel) and "Search subjects" in str(child.cget("text")):
                        widget.destroy()
                        break
        
        self.refresh_async()

    def _render_subjects_progressive(self):
        """Render subjects progressively in background thread."""
        try:
            term = (self.search_var.get() or "").strip()
            selected_year = self.year_var.get()
            
            # Build query based on filters
            if selected_year != "All Years":
                if term:
                    q = """SELECT DISTINCT sm.subject_id, sm.subject_code, sm.subject_name, sm.subject_type 
                           FROM subject_masters sm
                           JOIN curriculum_subjects cs ON sm.subject_id = cs.subject_id
                           JOIN curriculum_years cy ON cs.curriculum_year_id = cy.curriculum_year_id
                           WHERE cy.year = %s AND (sm.subject_code LIKE %s OR sm.subject_name LIKE %s)
                           ORDER BY sm.subject_code"""
                    params = (int(selected_year), f"%{term}%", f"%{term}%")
                else:
                    q = """SELECT DISTINCT sm.subject_id, sm.subject_code, sm.subject_name, sm.subject_type 
                           FROM subject_masters sm
                           JOIN curriculum_subjects cs ON sm.subject_id = cs.subject_id
                           JOIN curriculum_years cy ON cs.curriculum_year_id = cy.curriculum_year_id
                           WHERE cy.year = %s
                           ORDER BY sm.subject_code"""
                    params = (int(selected_year),)
                rows = self.controller.db_manager.execute_query(q, params)
            else:
                if term:
                    q = "SELECT subject_id, subject_code, subject_name, subject_type FROM subject_masters WHERE subject_code LIKE %s OR subject_name LIKE %s ORDER BY subject_code"
                    params = (f"%{term}%", f"%{term}%")
                    rows = self.controller.db_manager.execute_query(q, params)
                else:
                    rows = self.controller.db_manager.execute_query("SELECT subject_id, subject_code, subject_name, subject_type FROM subject_masters ORDER BY subject_code")
            
            if rows:
                subject_ids = [r.get('subject_id') for r in rows]
                assigned_map = self._batch_load_assigned_years(subject_ids)
                
                # Render all subjects at once on main thread
                self.after(0, self._render_all_subjects, rows, assigned_map)
            else:
                self.after(0, self._show_no_subjects)
                
        except Exception as e:
            print(f"Error in progressive render: {e}")
    
    def _render_all_subjects(self, rows, assigned_map):
        """Render all subjects at once on main thread."""
        try:
            for r in rows:
                subject_id = r.get('subject_id')
                assigned_years = assigned_map.get(subject_id, "None")
                
                # Skip if already rendered
                if subject_id in self._rendered_subjects:
                    continue
                self._rendered_subjects.add(subject_id)
                
                # Container for entire row
                container = ctk.CTkFrame(self.subjects_list)
                container.pack(fill="x", padx=0, pady=3)
                
                # Display frame
                display_frame = ctk.CTkFrame(container, fg_color="transparent")
                display_frame.pack(fill="x", padx=0, pady=0)
                display_frame.grid_columnconfigure(1, weight=1)
                
                # Subject info
                subject_label = ctk.CTkLabel(display_frame, text=f"{r.get('subject_code')} - {r.get('subject_name')} ({r.get('subject_type')})", anchor="w")
                subject_label.grid(row=0, column=0, sticky="w", padx=15, pady=8)
                
                # Curriculum label
                curriculum_label = ctk.CTkLabel(display_frame, text=f"Curriculum: {assigned_years}", text_color="gray", anchor="w")
                curriculum_label.grid(row=0, column=1, sticky="w", padx=20, pady=8)
                
                # Buttons
                edit_btn = ctk.CTkButton(display_frame, text="Edit", width=80, command=lambda sid=subject_id: self.open_edit(sid))
                edit_btn.grid(row=0, column=2, padx=5, pady=8)
                
                assign_btn = ctk.CTkButton(display_frame, fg_color="yellow", text_color="black", text="Assign", width=100, command=lambda sid=subject_id: self.open_assign(sid))
                assign_btn.grid(row=0, column=3, padx=5, pady=8)
                
                # Operations frame
                operations_frame = ctk.CTkFrame(container, fg_color="transparent")
                
                self.subject_row_frames[subject_id] = {
                    'display': display_frame,
                    'operations': operations_frame,
                    'container': container
                }
        except Exception as e:
            print(f"Error rendering all subjects: {e}")
    
    def _show_no_subjects(self):
        """Show message when no subjects found."""
        try:
            empty_frame = ctk.CTkFrame(self.subjects_list)
            empty_frame.pack(fill="both", expand=True, padx=5, pady=20)
            ctk.CTkLabel(empty_frame, text="No subjects found", font=ctk.CTkFont(size=14), text_color="gray").pack(pady=20)
        except Exception as e:
            print(f"Error showing no subjects: {e}")

    def _render_subjects(self):
        """Render subjects with current filters applied. Batches assigned-years queries. (Synchronous version)"""
        try:
            term = (self.search_var.get() or "").strip()
            selected_year = self.year_var.get()
            
            # Build query based on filters
            if selected_year != "All Years":
                # Filter by specific year
                if term:
                    q = """SELECT DISTINCT sm.subject_id, sm.subject_code, sm.subject_name, sm.subject_type 
                           FROM subject_masters sm
                           JOIN curriculum_subjects cs ON sm.subject_id = cs.subject_id
                           JOIN curriculum_years cy ON cs.curriculum_year_id = cy.curriculum_year_id
                           WHERE cy.year = %s AND (sm.subject_code LIKE %s OR sm.subject_name LIKE %s)
                           ORDER BY sm.subject_code"""
                    params = (int(selected_year), f"%{term}%", f"%{term}%")
                else:
                    q = """SELECT DISTINCT sm.subject_id, sm.subject_code, sm.subject_name, sm.subject_type 
                           FROM subject_masters sm
                           JOIN curriculum_subjects cs ON sm.subject_id = cs.subject_id
                           JOIN curriculum_years cy ON cs.curriculum_year_id = cy.curriculum_year_id
                           WHERE cy.year = %s
                           ORDER BY sm.subject_code"""
                    params = (int(selected_year),)
                rows = self.controller.db_manager.execute_query(q, params)
            else:
                # Show all subjects (no year filter)
                if term:
                    q = "SELECT subject_id, subject_code, subject_name, subject_type FROM subject_masters WHERE subject_code LIKE %s OR subject_name LIKE %s ORDER BY subject_code"
                    params = (f"%{term}%", f"%{term}%")
                    rows = self.controller.db_manager.execute_query(q, params)
                else:
                    rows = self.controller.db_manager.execute_query("SELECT subject_id, subject_code, subject_name, subject_type FROM subject_masters ORDER BY subject_code")
            
            if rows:
                # Batch load all assigned years at once (avoid N+1 queries)
                subject_ids = [r.get('subject_id') for r in rows]
                assigned_map = self._batch_load_assigned_years(subject_ids)
                
                for r in rows:
                    subject_id = r.get('subject_id')
                    assigned_years = assigned_map.get(subject_id, "None")
                    
                    # Container for entire row
                    container = ctk.CTkFrame(self.subjects_list)
                    container.pack(fill="x", padx=0, pady=3)
                    
                    # Display frame - shows subject info and buttons (using grid for better layout)
                    display_frame = ctk.CTkFrame(container, fg_color="transparent")
                    display_frame.pack(fill="x", padx=0, pady=0)
                    display_frame.grid_columnconfigure(1, weight=1)  # Make middle column expandable
                    
                    # Subject info
                    subject_label = ctk.CTkLabel(display_frame, text=f"{r.get('subject_code')} - {r.get('subject_name')} ({r.get('subject_type')})", anchor="w")
                    subject_label.grid(row=0, column=0, sticky="w", padx=15, pady=8)
                    
                    # Curriculum assignment label (in middle, expandable space)
                    curriculum_label = ctk.CTkLabel(display_frame, text=f"Curriculum: {assigned_years}", text_color="gray", anchor="w")
                    curriculum_label.grid(row=0, column=1, sticky="w", padx=20, pady=8)
                    
                    # Buttons on the right (fixed width)
                    edit_btn = ctk.CTkButton(display_frame, text="Edit", width=80, command=lambda sid=subject_id: self.open_edit(sid))
                    edit_btn.grid(row=0, column=2, padx=5, pady=8)
                    
                    assign_btn = ctk.CTkButton(display_frame, fg_color="yellow", text_color="black", text="Assign", width=100, command=lambda sid=subject_id: self.open_assign(sid))
                    assign_btn.grid(row=0, column=3, padx=5, pady=8)
                    
                    # Operations frame - for inline edit/assign controls (below the display, NOT packed initially)
                    operations_frame = ctk.CTkFrame(container, fg_color="transparent")
                    # Don't pack it initially - only pack when operations are active
                    
                    # Store both frames
                    self.subject_row_frames[subject_id] = {
                        'display': display_frame,
                        'operations': operations_frame,
                        'container': container
                    }
        except Exception as e:
            print(f"Error fetching subjects: {e}")

    def _batch_load_assigned_years(self, subject_ids):
        """Batch load assigned curriculum years for multiple subjects. Eliminates N+1 query problem."""
        if not subject_ids:
            return {}
        
        try:
            # Single query to get all assigned years
            placeholders = ",".join(["%s"] * len(subject_ids))
            q = f"""SELECT cs.subject_id, GROUP_CONCAT(cy.year ORDER BY cy.year DESC SEPARATOR ', ') as years
                    FROM curriculum_subjects cs
                    JOIN curriculum_years cy ON cs.curriculum_year_id = cy.curriculum_year_id
                    WHERE cs.subject_id IN ({placeholders})
                    GROUP BY cs.subject_id"""
            rows = self.controller.db_manager.execute_query(q, subject_ids) or []
            
            # Build map
            assigned_map = {}
            for r in rows:
                sid = r.get('subject_id')
                years = r.get('years') or "None"
                assigned_map[sid] = years
            
            # Fill in missing subjects
            for sid in subject_ids:
                if sid not in assigned_map:
                    assigned_map[sid] = "None"
            
            return assigned_map
        except Exception as e:
            print(f"Error batch loading assigned years: {e}")
            return {sid: "None" for sid in subject_ids}
