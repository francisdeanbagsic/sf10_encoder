import customtkinter as ctk
from tkinter import messagebox


class StrandManager(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        header = ctk.CTkLabel(self, text="Strand Manager", font=ctk.CTkFont(size=20, weight="bold"))
        header.grid(row=0, column=0, columnspan=2, pady=10)

        # Form: code, name, description
        ctk.CTkLabel(self, text="Strand Code:").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self.code_label = ctk.CTkLabel(self, text="(Auto-generated)", text_color="gray")
        self.code_label.grid(row=1, column=1, sticky="w", padx=10, pady=5)

        ctk.CTkLabel(self, text="Strand Name:").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.name_entry = ctk.CTkEntry(self, width=300)
        self.name_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5)

        ctk.CTkLabel(self, text="Description:").grid(row=3, column=0, sticky="ne", padx=10, pady=5)
        self.desc_entry = ctk.CTkTextbox(self, width=300, height=80)
        self.desc_entry.grid(row=3, column=1, sticky="w", padx=10, pady=5)

        self.add_btn = ctk.CTkButton(self, text="Add Strand", command=self.add_strand)
        self.add_btn.grid(row=4, column=0, columnspan=2, pady=10)
        # Message label (separate from the button so it doesn't overlap)
        self.msg = ctk.CTkLabel(self, text="", text_color="green")
        self.msg.grid(row=5, column=0, columnspan=2)
        self.msg_after_id = None
        
        # List of existing strands - full width
        self.list_frame = ctk.CTkScrollableFrame(self, label_text="Stored Strands")
        self.list_frame.grid(row=6, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(6, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Dictionary to store row frames for inline operations
        self.strand_row_frames = {}

        self.refresh()

    def refresh(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        self.strand_row_frames = {}  # clear mappings
        try:
            rows = self.controller.db_manager.execute_query("SELECT strand_id, strand_code, strand_name, description FROM strands ORDER BY strand_name")
            if rows:
                for r in rows:
                    strand_id = r.get('strand_id')
                    
                    # Container for entire row
                    container = ctk.CTkFrame(self.list_frame)
                    container.pack(fill="x", padx=0, pady=1)
                    
                    # Display frame - shows strand info and buttons
                    display_frame = ctk.CTkFrame(container, fg_color="transparent")
                    display_frame.pack(fill="x", padx=0, pady=0)
                    
                    title = f"{r.get('strand_code')} - {r.get('strand_name')}"
                    ctk.CTkLabel(display_frame, text=title).pack(side="left", padx=10, pady=5)
                    
                    ctk.CTkButton(display_frame, text="Edit", width=60, command=lambda rid=strand_id: self.open_edit(rid)).pack(side="right", padx=4, pady=3)
                    # ctk.CTkButton(display_frame, text="Delete",fg_color="red",text_color="white", width=60, command=lambda rid=strand_id: self.delete_strand(rid)).pack(side="right", padx=4, pady=3)
                    
                    # Operations frame - for inline edit controls (below the display, NOT packed initially)
                    operations_frame = ctk.CTkFrame(container, fg_color="transparent")
                    # Don't pack it initially - only pack when operations are active
                    
                    # Store both frames
                    self.strand_row_frames[strand_id] = {
                        'display': display_frame,
                        'operations': operations_frame,
                        'container': container
                    }
        except Exception as e:
            print(f"Error loading strands: {e}")

    def _get_next_strand_code(self):
        """Generate next strand code by finding highest existing code number."""
        try:
            rows = self.controller.db_manager.execute_query(
                "SELECT strand_code FROM strands ORDER BY strand_code DESC LIMIT 1"
            )
            if rows:
                last_code = rows[0].get('strand_code', 'STR000')
                # Extract number from format like "STR001"
                try:
                    num = int(last_code.replace('STR', '').replace('str', ''))
                    next_num = num + 1
                except:
                    next_num = 1
            else:
                next_num = 1
            return f"STR{next_num:03d}"
        except Exception as e:
            print(f"Error generating strand code: {e}")
            return "STR001"

    def _strand_name_exists(self, name):
        """Check if strand name already exists in database."""
        try:
            rows = self.controller.db_manager.execute_query(
                "SELECT strand_id FROM strands WHERE LOWER(strand_name) = LOWER(%s)",
                (name,)
            )
            return len(rows) > 0
        except Exception:
            return False

    def add_strand(self):
        name = self.name_entry.get().strip()
        desc = self.desc_entry.get("1.0", "end").strip()
        if not name:
            self._set_msg("Strand Name is required.", "red")
            return
        
        # Check for duplicates
        if self._strand_name_exists(name):
            self._set_msg(f"Strand '{name}' already exists.", "red")
            return
        
        code = self._get_next_strand_code()
        try:
            self.controller.db_manager.execute_query(
                "INSERT INTO strands (strand_code, strand_name, description, created_at) VALUES (%s, %s, %s, NOW())",
                (code, name, desc)
            )
            self._set_msg(f"Strand '{code}' added.", "green")
            self.name_entry.delete(0, "end")
            self.desc_entry.delete("1.0", "end")
            self.refresh()
            # Notify StudentForm to refresh strands list
            self._notify_student_form_refresh()
        except Exception as e:
            self._set_msg(f"Failed to add strand.", "red")
            print(f"Error: {e}")

    def open_edit(self, strand_id):
        try:
            rows = self.controller.db_manager.execute_query("SELECT strand_id, strand_code, strand_name, description FROM strands WHERE strand_id = %s", (strand_id,))
            if not rows:
                return
            r = rows[0]
            
            row_info = self.strand_row_frames.get(strand_id)
            if not row_info:
                return
            
            operations_frame = row_info['operations']
            # Clear operations frame and build inline edit widgets
            for w in operations_frame.winfo_children():
                w.destroy()
            
            # Make sure operations frame is visible
            operations_frame.pack(fill="x", padx=20, pady=0)
            
            # Show code as label (not editable)
            ctk.CTkLabel(operations_frame, text=f"Code: {r.get('strand_code')}", text_color="gray").pack(side='left', padx=6, pady=6)
            
            name_e = ctk.CTkEntry(operations_frame, width=280)
            name_e.insert(0, r.get('strand_name') or '')
            name_e.pack(side='left', padx=6, pady=6)
            
            def save_edit():
                new_name = name_e.get().strip()
                if not new_name:
                    self._set_msg('Strand Name required.', 'red')
                    return
                # Check if new name already exists (but allow same name for this strand)
                if new_name != r.get('strand_name') and self._strand_name_exists(new_name):
                    self._set_msg(f"Strand '{new_name}' already exists.", 'red')
                    return
                try:
                    self.controller.db_manager.execute_query(
                        "UPDATE strands SET strand_name=%s WHERE strand_id=%s",
                        (new_name, strand_id)
                    )
                    self._set_msg('Strand updated.', 'green')
                    self.refresh()
                    # Notify StudentForm to refresh strands list
                    self._notify_student_form_refresh()
                except Exception as e:
                    print(f'Failed to update strand: {e}')
                    self._set_msg('Failed to update strand.', 'red')
            
            def cancel_edit():
                for w in operations_frame.winfo_children():
                    w.destroy()
                operations_frame.pack_forget()  # Hide the operations frame when cancelled
            
            ctk.CTkButton(operations_frame, text='Save',fg_color="green",text_color="white", command=save_edit, width=80).pack(side='right', padx=6)
            ctk.CTkButton(operations_frame, text='Cancel',fg_color="red",text_color="white", command=cancel_edit, width=80).pack(side='right', padx=6)
        except Exception as e:
            print(f'Error opening inline edit: {e}')

    def delete_strand(self, strand_id):
        if not messagebox.askyesno("Confirm", "Delete this strand? This will cascade to curriculum subjects."):
            return
        try:
            self.controller.db_manager.execute_query("DELETE FROM strands WHERE strand_id = %s", (strand_id,))
            self.strand_row_frames.pop(strand_id, None)  # Remove from dictionary
            self.refresh()
            # Notify StudentForm to refresh strands list
            self._notify_student_form_refresh()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete strand: {e}")
    def _set_msg(self, text, color='green', timeout=2500):
        """Show a temporary message in the message label. Cancels any previous timer."""
        try:
            if getattr(self, 'msg_after_id', None):
                self.after_cancel(self.msg_after_id)
                self.msg_after_id = None
        except Exception:
            pass
        try:
            self.msg.configure(text=text, text_color=color)
        except Exception:
            # If msg widget isn't available for some reason, ignore
            return
        if timeout:
            self.msg_after_id = self.after(timeout, lambda: self.msg.configure(text=""))

    def _notify_student_form_refresh(self):
        """Notify StudentForm to refresh its strands list."""
        try:
            if "StudentForm" in self.controller.frames:
                student_form = self.controller.frames["StudentForm"]
                if hasattr(student_form, "load_strands"):
                    student_form.load_strands()
        except Exception as e:
            print(f"Error notifying StudentForm to refresh: {e}")
