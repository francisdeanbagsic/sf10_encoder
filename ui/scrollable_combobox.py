import customtkinter as ctk


class ScrollableComboBox(ctk.CTkFrame):
    """A customtkinter combobox with scrollable dropdown list."""
    
    def __init__(self, parent, values=None, command=None, width=200, **kwargs):
        super().__init__(parent, **kwargs)
        self.values = values or []
        self.command = command
        self._current_value = None
        self.dropdown_window = None
        
        # Main frame with entry and button
        self.grid_columnconfigure(0, weight=1)
        
        # Entry field
        self.entry = ctk.CTkEntry(self, width=width - 30, placeholder_text="Select...")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry.configure(state="readonly")
        
        # Dropdown button
        self.dropdown_btn = ctk.CTkButton(self, text="▼", width=30, command=self._toggle_dropdown)
        self.dropdown_btn.grid(row=0, column=1)
        
    def _toggle_dropdown(self):
        """Toggle the dropdown visibility."""
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            self.dropdown_window.destroy()
            self.dropdown_window = None
        else:
            self._show_dropdown()
    
    def _show_dropdown(self):
        """Show the scrollable dropdown."""
        if not self.values:
            return
        
        # Create toplevel dropdown window
        self.dropdown_window = ctk.CTkToplevel(self)
        self.dropdown_window.wm_overrideredirect(True)
        
        # Position dropdown below the combobox
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        self.dropdown_window.geometry(f"{self.winfo_width()}+{x}+{y}")
        
        # Create scrollable frame
        scrollable_frame = ctk.CTkScrollableFrame(self.dropdown_window, height=150)
        scrollable_frame.pack(fill="both", expand=True, padx=1, pady=1)
        
        # Prevent mousewheel scroll propagation on the TOPLEVEL window
        def _on_mousewheel(event):
            # Just return "break" to consume the event and prevent propagation
            return "break"
        
        # Bind to toplevel to intercept mousewheel
        self.dropdown_window.bind("<MouseWheel>", _on_mousewheel)
        self.dropdown_window.bind("<Button-4>", _on_mousewheel)
        self.dropdown_window.bind("<Button-5>", _on_mousewheel)
        
        # Also bind to scrollable frame
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel, add=True)
        scrollable_frame.bind("<Button-4>", _on_mousewheel, add=True)
        scrollable_frame.bind("<Button-5>", _on_mousewheel, add=True)
        
        if hasattr(scrollable_frame, '_canvas'):
            scrollable_frame._canvas.bind("<MouseWheel>", _on_mousewheel, add=True)
            scrollable_frame._canvas.bind("<Button-4>", _on_mousewheel, add=True)
            scrollable_frame._canvas.bind("<Button-5>", _on_mousewheel, add=True)
        
        # Add value buttons
        for value in self.values:
            btn = ctk.CTkButton(
                scrollable_frame,
                text=value,
                anchor="w",
                command=lambda v=value: self._select_value(v),
                fg_color="transparent",
                hover_color=("gray70", "gray30"),
                border_width=0
            )
            btn.pack(fill="x", padx=2, pady=2)
        
        # Focus dropdown window to detect clicks outside
        self.dropdown_window.focus()
        self.dropdown_window.bind("<FocusOut>", lambda e: self._close_dropdown())
    
    def _select_value(self, value):
        """Select a value from dropdown."""
        self._current_value = value
        self.entry.configure(state="normal")
        self.entry.delete(0, "end")
        self.entry.insert(0, value)
        self.entry.configure(state="readonly")
        
        if self.dropdown_window:
            try:
                self.dropdown_window.destroy()
            except Exception:
                pass
            self.dropdown_window = None
        
        if self.command:
            self.command(value)
    
    def _close_dropdown(self):
        """Close the dropdown."""
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            try:
                self.dropdown_window.destroy()
            except Exception:
                pass
            self.dropdown_window = None
    
    def close_dropdown(self):
        """Public method to close dropdown (for cleanup from parent)."""
        self._close_dropdown()
    
    def set(self, value):
        """Set the selected value."""
        if value in self.values or not value:
            self._select_value(value)
    
    def get(self):
        """Get the current selected value."""
        return self.entry.get()
    
    def configure_values(self, values):
        """Update the list of values."""
        self.values = values or []
    
    def configure(self, **kwargs):
        """Configure widget - supports 'values' parameter for compatibility."""
        if "values" in kwargs:
            self.configure_values(kwargs.pop("values"))
        return super().configure(**kwargs)
    
    def destroy(self):
        """Clean up dropdown window before destroying widget."""
        try:
            if self.dropdown_window and self.dropdown_window.winfo_exists():
                self.dropdown_window.destroy()
        except Exception:
            pass
        super().destroy()
    
    def cget(self, key):
        """Get widget configuration."""
        if key == "state":
            return self.entry.cget("state")
        return super().cget(key)


class SearchableComboBox(ctk.CTkFrame):
    """A searchable combobox with filtering dropdown."""
    
    def __init__(self, parent, values=None, command=None, width=200, **kwargs):
        super().__init__(parent, **kwargs)
        self.all_values = values or []
        self.filtered_values = self.all_values.copy()
        self.command = command
        self._current_value = None
        self.dropdown_window = None
        self.search_entry = None
        
        # Main frame with entry and button
        self.grid_columnconfigure(0, weight=1)
        
        # Search entry field (editable)
        self.entry = ctk.CTkEntry(self, width=width - 30, placeholder_text="Search subject...")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry.bind("<KeyRelease>", self._on_search_key)
        self.entry.bind("<Down>", lambda e: self._focus_dropdown_first())
        
        # Dropdown button
        self.dropdown_btn = ctk.CTkButton(self, text="▼", width=30, command=self._toggle_dropdown)
        self.dropdown_btn.grid(row=0, column=1)
        
    def _on_search_key(self, event):
        """Handle key release in search entry."""
        search_text = self.entry.get().lower()
        
        # Filter values based on search text
        self.filtered_values = [v for v in self.all_values if search_text in v.lower()]
        
        # Show dropdown with filtered values if text is entered
        if search_text:
            self._show_filtered_dropdown()
        elif self.dropdown_window and self.dropdown_window.winfo_exists():
            self.dropdown_window.destroy()
            self.dropdown_window = None
    
    def _toggle_dropdown(self):
        """Toggle the dropdown visibility."""
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            self.dropdown_window.destroy()
            self.dropdown_window = None
        else:
            self.filtered_values = self.all_values.copy()
            self._show_filtered_dropdown()
    
    def _focus_dropdown_first(self):
        """Focus on first item in dropdown."""
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            self.dropdown_window.focus()
    
    def _show_filtered_dropdown(self):
        """Show dropdown with filtered values."""
        if not self.filtered_values:
            if self.dropdown_window and self.dropdown_window.winfo_exists():
                try:
                    self.dropdown_window.destroy()
                except Exception:
                    pass
            self.dropdown_window = None
            return
        
        # Close existing dropdown if any
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            try:
                self.dropdown_window.destroy()
            except Exception:
                pass
        
        # Create toplevel dropdown window
        self.dropdown_window = ctk.CTkToplevel(self)
        self.dropdown_window.wm_overrideredirect(True)
        
        # Position dropdown below the combobox
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        self.dropdown_window.geometry(f"{self.winfo_width()}+{x}+{y}")
        
        # Create scrollable frame
        scrollable_frame = ctk.CTkScrollableFrame(self.dropdown_window, height=150)
        scrollable_frame.pack(fill="both", expand=True, padx=1, pady=1)
        
        # Prevent mousewheel scroll propagation on the TOPLEVEL window
        def _on_mousewheel(event):
            # Just return "break" to consume the event and prevent propagation
            return "break"
        
        # Bind to toplevel to intercept mousewheel
        self.dropdown_window.bind("<MouseWheel>", _on_mousewheel)
        self.dropdown_window.bind("<Button-4>", _on_mousewheel)
        self.dropdown_window.bind("<Button-5>", _on_mousewheel)
        
        # Also bind to scrollable frame
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel, add=True)
        scrollable_frame.bind("<Button-4>", _on_mousewheel, add=True)
        scrollable_frame.bind("<Button-5>", _on_mousewheel, add=True)
        
        if hasattr(scrollable_frame, '_canvas'):
            scrollable_frame._canvas.bind("<MouseWheel>", _on_mousewheel, add=True)
            scrollable_frame._canvas.bind("<Button-4>", _on_mousewheel, add=True)
            scrollable_frame._canvas.bind("<Button-5>", _on_mousewheel, add=True)
        
        # Add filtered value buttons
        for value in self.filtered_values:
            btn = ctk.CTkButton(
                scrollable_frame,
                text=value,
                anchor="w",
                command=lambda v=value: self._select_value(v),
                fg_color="transparent",
                hover_color=("gray70", "gray30"),
                border_width=0
            )
            btn.pack(fill="x", padx=2, pady=2)
        
        # Bind focus out to close dropdown
        self.dropdown_window.bind("<FocusOut>", lambda e: self._close_dropdown())
    
    def _select_value(self, value):
        """Select a value from dropdown."""
        self._current_value = value
        self.entry.delete(0, "end")
        self.entry.insert(0, value)
        
        if self.dropdown_window:
            try:
                self.dropdown_window.destroy()
            except Exception:
                pass
            self.dropdown_window = None
        
        if self.command:
            self.command(value)
    
    def _close_dropdown(self):
        """Close the dropdown."""
        if self.dropdown_window and self.dropdown_window.winfo_exists():
            try:
                self.dropdown_window.destroy()
            except Exception:
                pass
            self.dropdown_window = None
    
    def close_dropdown(self):
        """Public method to close dropdown (for cleanup from parent)."""
        self._close_dropdown()
    
    def set(self, value):
        """Set the selected value."""
        if value in self.all_values or not value:
            self._current_value = value
            self.entry.delete(0, "end")
            if value:
                self.entry.insert(0, value)
    
    def get(self):
        """Get the current selected value."""
        return self.entry.get()
    
    def configure_values(self, values):
        """Update the list of values."""
        self.all_values = values or []
        self.filtered_values = self.all_values.copy()
    
    def configure(self, **kwargs):
        """Configure widget - supports 'values' parameter for compatibility."""
        if "values" in kwargs:
            self.configure_values(kwargs.pop("values"))
        return super().configure(**kwargs)
    
    def destroy(self):
        """Clean up dropdown window before destroying widget."""
        try:
            if self.dropdown_window and self.dropdown_window.winfo_exists():
                self.dropdown_window.destroy()
        except Exception:
            pass
        super().destroy()
    
    def cget(self, key):
        """Get widget configuration."""
        if key == "state":
            return self.entry.cget("state")
        return super().cget(key)
